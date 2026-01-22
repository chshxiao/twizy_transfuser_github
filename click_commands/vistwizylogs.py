import os
import time
from multiprocessing.connection import Client

import click
import cv2
import numpy as np
import onnxruntime
import torch
from glob import glob
from tqdm import tqdm

from click_commands.click_options import add_options
from click_commands.click_options import shared_options
from inference_visualization_utils import get_waypoints_on_histogram_image
from inference_visualization_utils import place_target_point_on_img
from log_utils import get_run_dir
from onnx_model_loader import onnx_model_loading_scheme
from onnx_model_loader import run_onnx_model
from pickle_utils import load_pickle
from transfuser_lidar_common import lidar_to_histogram_features
from lidar_handler_vis import LidarHandlerVisualization
from config import GlobalConfig


def move_dict_to_device(dct, device):
    return {k: v.to(device) for k, v in dct.items() if torch.is_tensor(v)}


def convert_tstamp_to_time(ref_tstamp, tstamp):
    return (tstamp - ref_tstamp) / 1e9


def convert_log_tstamps_to_time(twizy_logs_objs, control_pid_logs_objs):
    twizy_logs_min_tstamp = min([v['tstamp'] for v in twizy_logs_objs[0]['msgs'].values()])
    first_key = next(iter(control_pid_logs_objs))
    control_pid_logs_min_tstamp = control_pid_logs_objs[first_key][0]['carla_coords_tstamp']

    min_tstamp = min(twizy_logs_min_tstamp, control_pid_logs_min_tstamp)

    for frame_counter_key in twizy_logs_objs:
        for message_key in twizy_logs_objs[frame_counter_key]['msgs']:
            twizy_logs_objs[frame_counter_key]['msgs'][message_key]['time'] = convert_tstamp_to_time(
                min_tstamp, twizy_logs_objs[frame_counter_key]['msgs'][message_key]['tstamp']
            )

    for frame_counter_key in control_pid_logs_objs:
        for control_pid_log_msg in control_pid_logs_objs[frame_counter_key]:
            control_pid_log_msg['carla_coords_time'] = \
                convert_tstamp_to_time(min_tstamp, control_pid_log_msg['carla_coords_tstamp'])


def drop_few_last_frames_with_same_carla_coords_tstamp(twizy_logs_objs):
    keys = list(twizy_logs_objs.keys())

    while 1:
        if twizy_logs_objs[keys[-1]]['msgs']['carla_coords']['tstamp'] == \
                twizy_logs_objs[keys[-2]]['msgs']['carla_coords']['tstamp']:
            del twizy_logs_objs[keys[-1]]
            keys.pop()
        else:
            break


def append_control_pid_msg(frame_counter, control_pid_logs_objs, control_pid_msgs, control_pid_msgs_counter):
    if frame_counter not in control_pid_logs_objs:
        control_pid_logs_objs[frame_counter] = []

    control_pid_logs_objs[frame_counter].append(control_pid_msgs[control_pid_msgs_counter])


def rearrange_log_objs_by_time(twizy_logs_objs, control_pid_logs_objs):
    control_pid_msgs = [x for v in control_pid_logs_objs.values() for x in v]

    control_pid_logs_objs = {}
    control_pid_msgs_counter = 0

    for frame_counter in twizy_logs_objs:
        inference_carla_coord_tstamp = twizy_logs_objs[frame_counter]['msgs']['carla_coords']['tstamp']

        while control_pid_msgs_counter < len(control_pid_msgs) \
                and control_pid_msgs[control_pid_msgs_counter]['carla_coords_tstamp'] < inference_carla_coord_tstamp:
            append_control_pid_msg(frame_counter - 1, control_pid_logs_objs, control_pid_msgs, control_pid_msgs_counter)
            control_pid_msgs_counter += 1

    while control_pid_msgs_counter < len(control_pid_msgs):
        append_control_pid_msg(frame_counter, control_pid_logs_objs, control_pid_msgs, control_pid_msgs_counter)
        control_pid_msgs_counter += 1

    inference_carla_coord_times = [v['msgs']['carla_coords']['time'] for v in twizy_logs_objs.values()]
    control_pid_carla_coords_times = {k: [e['carla_coords_time'] for e in v] for k, v in control_pid_logs_objs.items()}

    return


def get_logs_objs(runs_dir, specific_dir=None):
    run_dir = get_run_dir(runs_dir, specific_dir)

    out_images_dir = os.path.join(run_dir, 'images')
    os.makedirs(out_images_dir, exist_ok=True)

    rear_images_dir = os.path.join(run_dir, 'rear_cam')

    combined_images_dir = os.path.join(run_dir, 'combined_images')
    os.makedirs(combined_images_dir, exist_ok=True)

    logs_dir = os.path.join(run_dir, 'logs', 'processed_logs')

    twizy_logs_fp = os.path.join(logs_dir, 'twizy_logs.pickle')
    control_pid_logs_fp = os.path.join(logs_dir, 'control_pid_logs.pickle')

    twizy_logs_objs = load_pickle(twizy_logs_fp)
    control_pid_logs_objs = load_pickle(control_pid_logs_fp)

    return twizy_logs_objs, control_pid_logs_objs, out_images_dir, rear_images_dir, combined_images_dir


@click.command(help="Visualize waypoints")
@click.option('--runs_dir', required=True)
@click.option('--should_visualize_torch_waypoints', type=bool, default=False)
@click.option('--should_visualize_onnx_waypoints', type=bool, default=False)
@click.option('--should_combine_and_save_front_and_rear_images', type=bool, default=False)
@click.option('--specific_dir', type=str, default=None)
@add_options(shared_options)
def vistwizylogs(**options):
    onnxruntime.set_default_logger_severity(3)

    runs_dir = options['runs_dir']

    twizy_logs_objs, control_pid_logs_objs, images_dir, rear_images_dir, combined_images_dir = \
        get_logs_objs(runs_dir, specific_dir=options['specific_dir'])

    print(f'Missing frame_counter keys from control_pid_logs:'
          f' {sorted(set(twizy_logs_objs.keys()) - set(control_pid_logs_objs.keys()))}')

    convert_log_tstamps_to_time(twizy_logs_objs, control_pid_logs_objs)
    drop_few_last_frames_with_same_carla_coords_tstamp(twizy_logs_objs)
    # rearrange_log_objs_by_time(twizy_logs_objs, control_pid_logs_objs)

    if options['should_combine_and_save_front_and_rear_images']:
        combine_and_save_front_and_rear_images(combined_images_dir, rear_images_dir, twizy_logs_objs)

    if options['should_visualize_torch_waypoints']:
        print('Connecting to localhost:6001...')
        while True:
            try:
                send_conn = Client(('localhost', 6001))
                break
            except ConnectionRefusedError:
                time.sleep(0.1)
        print('Connected to localhost:6001!')

    device = torch.device('cuda:0')

    if options['should_visualize_onnx_waypoints']:
        ort_session = onnx_model_loading_scheme(options['model_loading_scheme'])

    lh = LidarHandlerVisualization(torch.device('cpu'))

    for i in tqdm(range(len(twizy_logs_objs)), 'Data dicts'):
        additional_waypoints = None
        if options['should_visualize_torch_waypoints']:
            data_dict_torch = twizy_logs_objs[i]['inference']['data_dict_cpu']
            data_dict_np = {k: v.numpy() if torch.is_tensor(v) else v for k, v in data_dict_torch.items()}

            send_conn.send(data_dict_np)
            response = send_conn.recv()
            torch_pred = response['waypoints']
            additional_waypoints = [torch_pred[0]]

        twizy_logs_objs[i]['inference']['data_dict_cpu']['lidar'] = lidar_to_histogram_features(
            twizy_logs_objs[i]['inference']['data_dict_cpu']['lidar'], clip_bottom_lidar=GlobalConfig.clip_bottom_lidar)
        twizy_logs_objs[i]['inference']['data_dict_cpu']['lidar'] = torch.tensor(np.expand_dims(
            twizy_logs_objs[i]['inference']['data_dict_cpu']['lidar'], axis=0))

        data_dict = move_dict_to_device(twizy_logs_objs[i]['inference']['data_dict_cpu'], device)

        if options['should_visualize_onnx_waypoints']:
            pred = run_onnx_model(ort_session, data_dict)
            pred = pred[0].cpu().detach().numpy()
        else:
            pred = None

        histogram_img_above = data_dict['lidar'][0][1].cpu().numpy()
        histogram_img_above = np.rot90(np.rot90(histogram_img_above))
        histogram_img_above = (cv2.cvtColor(histogram_img_above, cv2.COLOR_GRAY2RGB) * 255).astype(np.uint8)
        histogram_img = histogram_img_above

        if GlobalConfig.clip_bottom_lidar:
            histogram_img_below = data_dict['lidar'][0][0].cpu().numpy()
            histogram_img_below = np.rot90(np.rot90(histogram_img_below))
            histogram_img_below = (cv2.cvtColor(histogram_img_below, cv2.COLOR_GRAY2RGB) * 125).astype(np.uint8)
            histogram_img += histogram_img_below
            histogram_img[histogram_img > 255] = 255

        scale_factor = 2
        twizy_predicted_waypoints = twizy_logs_objs[i]['inference']['waypoints'][0].cpu().numpy()
        prediction_img = get_waypoints_on_histogram_image(histogram_img,
                                                          predicted_waypoints=twizy_predicted_waypoints,
                                                          groundtruth_waypoints=pred,
                                                          scale_factor=scale_factor,
                                                          additional_waypoints=additional_waypoints)
        prediction_img = place_target_point_on_img(
            prediction_img, data_dict['target_point'][0].cpu().numpy(),
            scale_factor=scale_factor, color='g', circle_radius=2)

        if i in control_pid_logs_objs:
            aim_point = control_pid_logs_objs[i][0]['aim_fixed'].copy()
            aim_timestamp = control_pid_logs_objs[i][0]['aim_aligned'].copy()
            # aim_point[1] *= -1
            # aim_point = np.array([twizy_logs_objs[i]['control_pid']['aim'][0], -twizy_logs_objs[i]['control_pid']['aim'][1]])
            prediction_img = place_target_point_on_img(
                prediction_img, aim_point,
                scale_factor=scale_factor, color='b', circle_radius=1)

            # Real-time waypoint
            # prediction_img = place_target_point_on_img(
            #     prediction_img, aim_timestamp,
            #     scale_factor=scale_factor, color='y', circle_radius=1)

        resized_cam_img = cv2.resize((np.moveaxis(data_dict['img'].cpu().numpy()[0], 0, -1) * 255).astype(np.uint8),
                                     (256 * scale_factor, 256 * scale_factor))

        resized_cam_img = lh.create_rot_lidar_image(
            resized_cam_img, f"{0.0} [{0.3777}, {0.0}, 0]", twizy_predicted_waypoints, scale_factor=scale_factor)

        concat_img = np.concatenate((prediction_img, resized_cam_img), axis=1)
        height, width, _ = concat_img.shape

        def get_angle(aim):
            angle = np.pi / 2 - np.arctan2(-aim[1], aim[0])
            angle = np.arctan2(np.sin(angle), np.cos(angle))
            return np.degrees(angle)

        if i in control_pid_logs_objs:
            aim_angles = [get_angle(msg['aim_fixed']) for msg in control_pid_logs_objs[i]]
            aim_angles_corrected = [get_angle(msg['aim_fixed_corrected']) for msg in control_pid_logs_objs[i]]
            steers = [msg['control_pid']['steer2'] for msg in control_pid_logs_objs[i]]

            def two_decimals(l):
                return [float("%.2f" % a) for a in l]

            aim_angles = two_decimals(aim_angles)
            aim_angles_corrected = two_decimals(aim_angles_corrected)
            steers = two_decimals(steers)

            cv2.putText(concat_img, f'angle = {aim_angles}', (0, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (255, 255, 255))
            cv2.putText(concat_img, f'angle_corrected = {aim_angles_corrected}', (0, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (255, 255, 255))
            cv2.putText(concat_img, f'steer = {steers}', (0, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (255, 255, 255))
            # cv2.putText(concat_img, f'twist.z = {twizy_logs_objs[i]["publish_twist"]["twist_angular_z"]}', (0, 75),
            #             cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255))

        cv2.imwrite(os.path.join(images_dir, f'{i}.png'), concat_img)

        continue

    return


def combine_and_save_front_and_rear_images(combined_images_dir, rear_images_dir, twizy_logs_objs):
    front_images = [v['msgs']['img_msg']['image'] for k, v in twizy_logs_objs.items()]
    rear_images_fps = glob(os.path.join(rear_images_dir, '*.png'))
    rear_images_fps = sorted(rear_images_fps)
    rear_images = [cv2.imread(fp) for fp in rear_images_fps]

    for i in range(min(len(front_images), len(rear_images))):
        cv2.imwrite(os.path.join(combined_images_dir, f'{i:04d}.png'),
                    np.concatenate((front_images[i], rear_images[i + 227]), axis=1))
