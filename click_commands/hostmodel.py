import click
import numpy as np
import torch
import time

from multiprocessing.connection import Listener
from click_commands.click_options import add_options
from click_commands.click_options import shared_options
from config import RunConfig
from onnx_model_loader import run_onnx_model
from transfuser_lidar_common import generate_histograms
from onnx_model_loader import onnx_model_loading_scheme
from transfuser_lidar_common import lidar_to_histogram_features
from common_tools import static_vars
from camera_lidar_matching import cache_cam_lidar
from camera_lidar_matching import calculate_cam_lidar_offset
from log_utils import log_error
from config import GlobalConfig


@static_vars(waypoints_old_1=None)
@static_vars(waypoints_old_2=None)
@static_vars(image_timestamp_old_1=None)
@static_vars(image_timestamp_old_2=None)
@click.command(help="Host model")
@add_options(shared_options)
def hostmodel(**options):
    options['num_workers'] = 0
    options['dataset_type'] = 'no_op'

    run_config = RunConfig()
    run_config.batch_size = 1
    run_config.should_shuffle_train = False

    ort_session = onnx_model_loading_scheme(options['model_loading_scheme'])

    print(options['model_loading_scheme'])
    print('Listening for connections...')
    listener = Listener(('localhost', 6000))

    while True:
        recv_conn = listener.accept()
        print('Connection accepted from', listener.last_accepted)

        try:
            while True:
                data_dict = recv_conn.recv()
                cam_lidar_dict = data_dict['cam_lidar_dict']

                if isinstance(data_dict['speed'], np.ndarray):
                    data_dict = convert_numpy_data_dict_to_torch(data_dict)

                if hostmodel.waypoints_old_2 is not None and options['cache_hostmodel'] and cam_lidar_dict is not None:
                    cache_path = cam_lidar_dict['hostmodel_logs_fp']
                    cache_path = '/'.join(cache_path.split('/')[:-1]) + '/cached_hostmodel_plot.pickle'
                    cache_cam_lidar(cache_path,
                                    hostmodel.waypoints_old_1,
                                    hostmodel.waypoints_old_2,
                                    hostmodel.image_timestamp_old_1,
                                    hostmodel.image_timestamp_old_2,
                                    cam_lidar_dict['image_timestamp'],
                                    cam_lidar_dict['lidar_timestamp'])

                if hostmodel.waypoints_old_2 is not None and cam_lidar_dict is not None:
                    try:
                        cam_point, lidar_point, cam_theta, lidar_theta = calculate_cam_lidar_offset(hostmodel.waypoints_old_2,
                                                                                                    hostmodel.image_timestamp_old_2,
                                                                                                    cam_lidar_dict['image_timestamp'],
                                                                                                    cam_lidar_dict['lidar_timestamp'])

                        histograms, _ = generate_histograms(lidar_point[0], lidar_point[1], lidar_theta, cam_point[0],
                                                            cam_point[1], cam_theta, data_dict['lidar'].cpu(),
                                                            clip_bottom_lidar=GlobalConfig.clip_bottom_lidar)

                    except ValueError as ve:
                        log_error(log_path=cam_lidar_dict['hostmodel_logs_fp'], msg=ve, log_level='WARNING', data=data_dict)
                        histograms = lidar_to_histogram_features(data_dict['lidar'].cpu(),
                                                                 clip_bottom_lidar=GlobalConfig.clip_bottom_lidar)

                else:
                    histograms = lidar_to_histogram_features(data_dict['lidar'].cpu(),
                                                             clip_bottom_lidar=GlobalConfig.clip_bottom_lidar)

                histograms = np.expand_dims(histograms, axis=0)
                histograms = torch.from_numpy(histograms).to('cuda:0')
                data_dict['lidar'] = histograms

                start_time = time.time()
                waypoints = run_onnx_model(ort_session, data_dict)
                print(f'Hostmodel time: {time.time() - start_time}')
                print(options['model_loading_scheme'])

                if cam_lidar_dict is not None:
                    hostmodel.waypoints_old_2 = hostmodel.waypoints_old_1
                    hostmodel.waypoints_old_1 = waypoints
                    hostmodel.image_timestamp_old_2 = hostmodel.image_timestamp_old_1
                    hostmodel.image_timestamp_old_1 = cam_lidar_dict['image_timestamp']

                recv_conn.send({
                    'waypoints': waypoints.detach() if ort_session is None else waypoints,
                    'histograms': histograms.detach()
                })
        except Exception as e:
            print(e)


def convert_numpy_data_dict_to_torch(data_dict):
    return {k: torch.tensor(v, device=torch.device('cuda:0')) if isinstance(v, np.ndarray) else v
            for k, v in data_dict.items()}
