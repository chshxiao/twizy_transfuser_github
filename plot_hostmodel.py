import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import argparse

from common_tools import static_vars
from transfuser_common import expand_waypoints_and_get_timestamps
from trajectory_inteprolator_cpp import TrajectoryInterpolatorCPP
from common_tools import read_pickle
matplotlib.use('Agg')


@static_vars(cnt=0)
def calculate_cam_lidar(waypoints_old_1, waypoints_old_2, image_timestamp_old_1,
                        image_timestamp_old_2, image_timestamp, lidar_timestamp):

    waypoints_extended_2, waypoints_tstamps_2 = expand_waypoints_and_get_timestamps(waypoints_old_2,
                                                                                    image_timestamp_old_2)

    assert waypoints_tstamps_2[-1] >= image_timestamp >= waypoints_tstamps_2[0], 'Image out of waypoint bonds'
    assert waypoints_tstamps_2[-1] >= lidar_timestamp >= waypoints_tstamps_2[0], 'Lidar out of waypoint bonds'

    ti = TrajectoryInterpolatorCPP(waypoints_extended_2, waypoints_tstamps_2)

    cam_point = ti.get_point(image_timestamp)
    lidar_point = ti.get_point(lidar_timestamp)

    curve = np.zeros([20, 2])
    tstamp = np.linspace(waypoints_tstamps_2[0] - 100e6, waypoints_tstamps_2[-1], 20)

    for i in range(20):
        curve[i, :] = ti.get_point(tstamp[i])

    fig = plt.figure()
    plt.plot(cam_point[1], cam_point[0], 'k*')
    plt.plot(lidar_point[1], lidar_point[0], 'ko')

    plt.plot(curve[:, 1], curve[:, 0], 'g')

    plt.plot(waypoints_extended_2[:, 1], waypoints_extended_2[:, 0], 'bx')

    plt.legend(['Camera point', 'Lidar point', 'Fitted curve', 'Waypoints delayed by 2 cycles'])

    plt.savefig(f'{args.plot_path}{calculate_cam_lidar.cnt}')

    calculate_cam_lidar.cnt += 1
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cached_data_path', type=str, required=True)
    parser.add_argument('--plot_path', type=str, required=True)
    args = parser.parse_args()

    DATA = read_pickle(args.cached_data_path)
    for data in DATA:
        calculate_cam_lidar(data['waypoints_old_1'],
                            data['waypoints_old_2'],
                            data['image_timestamp_old_1'],
                            data['image_timestamp_old_2'],
                            data['image_timestamp'],
                            data['lidar_timestamp'])
