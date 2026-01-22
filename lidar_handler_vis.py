import torch
import numpy as np
import cv2

from lidar_to_image_transform import LidarToImageTransformer
from transfuser_lidar_common import rotate_lidar


class LidarHandlerVisualization:
    def __init__(self, device):
        self.device = device
        self.lidar_to_image_transformer = LidarToImageTransformer()

    def generate_images(self, resized_cam_img, normal_lidar, scale_factor=2):
        lidar_transformed = self.lidar_to_image_transformer.transform(torch.tensor(normal_lidar), identity_matrix=True)
        lidar_transformed[:, 0] = lidar_transformed[:, 0] / 7.5 * scale_factor / 2 + 150  # recenter waypoints
        lidar_transformed[:, 1] = lidar_transformed[:, 1] / 4.687 * scale_factor   # recenter waypoints
        lidar_transformed = np.int_(lidar_transformed)

        for j in range(np.shape(lidar_transformed)[0]):
            cv2.circle(resized_cam_img, lidar_transformed[j, :], 1, [0, 255, 0], 5)
        return resized_cam_img

    def create_rot_lidar_image(self, resized_cam_img, rot_lidar_params, coords, scale_factor=2):
        coords = np.insert(coords, [0], [0, 0], axis=0) # expand waypoints

        lidar_orig_coords = np.ones([5, 3]) * 2
        lidar_orig_coords[:, 0] = coords[:, 1] / 10 + 0.3  # Move waypoints to the bottom
        lidar_orig_coords[:, 1] = coords[:, 0] * (-1) + 0.2  # Move waypoints to the center
        lidar_orig_coords = np.float32(lidar_orig_coords)
        lidar_orig_coords = torch.tensor(lidar_orig_coords)

        rotated_normal_lidar = rotate_lidar(self.device, rot_lidar_params, lidar_orig_coords)

        resized_cam_img_waypoint = self.generate_images(resized_cam_img, rotated_normal_lidar, scale_factor=scale_factor)
        return resized_cam_img_waypoint
