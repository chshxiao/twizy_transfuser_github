# Transfuser v0.4.0

# Key Updates

---

## General

---

### Transfuser repository
Updates on [Transfuser](https://gitlab.com/wingdrive/transfuser):

### Inference_node repository
Updates on [Inference node](https://gitlab.com/wingdrive/inference_node):

### Darwin_rosbag_decoder
Updates on [Darwin rosbag decoder](https://gitlab.com/wingdrive/darwin_rosbag_decoder)

### Common repository
Updates on [Common repository](https://gitlab.com/wingdrive/common)

## API

---

## Performance

---

## Packages

---

## Known issues

---

<br />

<br />

<br />

<br />

<br />

# Transfuser v0.3.0

# Announcements

- Transition from PyTorch to ONNX
- Replacing wdtransfuser with twizy_transfuser on Twizy

# Key Updates

---

## General

---
- New release with new features in transfuser repository and patches:
  - added logs for debugging
  - ONNX model
  - Updated model 
    - GRUCells are replaced with GRU
    - AdaptiveAvgPooling is replaces with multiple AvgPooling
- Added new repository, twizy_transfuser, with bare-bones transfuser for additional layers of protection for model structure.

### Twizy transfuser repository

- [ ] [Twizy transfuser](https://gitlab.com/wingdrive/twizy_transfuser) repository is added with bare-bones wdtransfuser content for downloading it to Twizy.
- This is necessary step for protecting the model structure, training configuration, data preprocessing, etc.
- Repository is also updated with ONNX transfuser model which adds some layers of protection to the model structure.
- It doesn't accept pytorch model, only onnx type. Script for conversion PyTorch to ONNX is located in [Transfuser](https://gitlab.com/wingdrive/transfuser)
repository on branch [petar/lstm](https://gitlab.com/wingdrive/transfuser/-/tree/petar/lstm).

#### Inference:
- Decreased inference time (about twice) with ONNX Runtime optimization (~20ms).

#### Files:
- Conversion for pytorch to onnx [PyTorch to ONNX](https://gitlab.com/wingdrive/transfuser/-/blob/petar/lstm/convert_pytorch_to_onnx.py)
- Hostmodel form twizy tranfuser repository [Hostmodel](https://gitlab.com/wingdrive/twizy_transfuser/-/blob/main/click_commands/hostmodel.py)

#### Config:
Added new configuration for loading onnx model `--new model_loading_scheme :onnx_path=...`.


### Transfuser repository

#### Updates on [Transfuser](https://gitlab.com/wingdrive/transfuser):

- [ ] [Petar/lstm branch](https://gitlab.com/wingdrive/transfuser/-/commits/petar/lstm)
- Model is updated to accept ONNX conversion.
- Added PyTorch to ONNX conversion and verification.
- Updated Dockerfile.
- Added patch for loading old trained weights to the new model.
- Moved ONNX Runtime section to the new [Twizy transfuser](https://gitlab.com/wingdrive/twizy_transfuser).


- [ ] [Main branch](https://gitlab.com/wingdrive/transfuser/-/commits/main)
- Added logs for testing and patches for logs visualization
- Applied Twizy changes to main repository.

- [ ] [Twizy changes](https://gitlab.com/wingdrive/transfuser/-/commits/twizy_changes)
- Patched-up with 13.11.2022 changes.
- Unified Twizy log visualization for both Twizy and local machines

### Inference_node repository

#### Updates on [Inference node](https://gitlab.com/wingdrive/inference_node):

- [ ] [Petar/lstm branch](https://gitlab.com/wingdrive/inference_node/-/commits/petar/lstm)
- Updated GSP interpolator from PyTorch Model to ONNX model for inference and protection.

#### Infertence:
- Inference is decreased on `carla_coord_node.py` to the ~8ms.

### Common repository
Updates on [Common repository](https://gitlab.com/wingdrive/common)

- Moved shared functions between wdtransfuser and twizy_transfuser to common repository.
- Update carla outliers handler to account for non stationary starts
- Move config.py to common from wdtransfuser

## API

---

### PyTorch to ONNX conversion 

Convert PyTorch model to onnx with following command:
```
python3 convert_pytorch_to_onnx.py --dummy_input /model_ckpt/data_dict.pickle --onnx_model_path /model_ckpt/best.onnx --pytorch_model_path /model_ckpt/best.pth
```
- `--dummy_input` - Input example for Pytorch.onnx conversion
- `--onnx_model_path` - Path to the new .onnx model
- `--pytorch_model_path` - Path to the pre-trained model

## Performance

---
- Decreased inference time by converting model to ONNX model.
- Increased stability of model

## Packages

---

- ONNX Packages:
  - ONNX 3.16.0
  - ONNX Runtime-gpu 1.6
  - Pickle5
- For converting PyTorch to ONNX:
  - Update torch to 1.12.0
  - Update torchvision to 0.13.0
  - Return torch to 1.9.0 and torchvision to 0.10.0 for testing

## Known issues

---

- Twizy still oscillates while taking turn
- Merging `main` and `petar/lstm` branches on `inference_node` repository
- Slow PID updating

<br />

<br />

<br />

<br />

<br />

# Transfuser v0.2.0

# Key Updates

---

## General

---

- Increased real-time accuracy with camera and lidar aliening.
- Updated `aim` from using third waypoint to the real-time point.
- Updated `carla_coords_node` to use LSTM network for predicting/interpolating target_point.
- Added infrastructure for creating/training/visualizing of LSTM GSP interpolator.
- Created CPP version of Trajectory interpolator for waypoint, target point, etc. interpolation.
- Created CPP version of binary search.
- Patched-up training
- Added offsetting of current Twizy position (camera, lidar and position) and syncing camera and lidar for better maneuvering training

### Transfuser repository
Updates on [Transfuser](https://gitlab.com/wingdrive/transfuser):

- [ ] [Petar/lstm branch](https://gitlab.com/wingdrive/transfuser/-/commits/petar/lstm)
- Created GSP Interpolator as a LSTM network for predicting gsp coordinated in real-time based on unstable arriving GSP info.
- Added infrastructure for loading data for GSP interpolator training, training script, and model.
- Model is adapted to accept ONNX conversion.

#### Inference:
Inference is decreased on `carla_coord_node` process to ~10ms by using CPP Interpolator and LSTM network instead of old Trajectory Interpolator only.

- [ ] [Main branch](https://gitlab.com/wingdrive/transfuser/-/commits/main)
- Updated `create_train_val_dataset`
- Partial merging with [Petar/lstm branch](https://gitlab.com/wingdrive/transfuser/-/commits/petar/lstm)
- Move all click options (hostmodel, train, debug, etc.) click command to separate file
- Added `freezeweightsdebug click command`
- Refactored model loading and saving encoder outputs dataset
- Update create_train_val_dataset.py to parse rosbag dirs that are organized into folders by route type
- Fixed head only training
- Receive 3d lidar point cloud as part of hostmodel message and convert it to histograms. Return both waypoints and histograms as response.
- Added offsetting current position of Twizy for better training for recovering from stepping out of wanted path.
  - Added CPP version of binary search for offsetting current position of Twizy.
  - Added Camera homography transformation to match position and orientation offset.
  - Added Lidar offset and transformation to histogram.
- Syncing camera and lidar

### Inference_node repository
Updates on [Inference node](https://gitlab.com/wingdrive/inference_node):

- [ ] [Main branch](https://gitlab.com/wingdrive/transfuser/-/commits/main)
- Remove code dependencies on transfuser
- Read target points from dataset_carla.pickle instead of dataset_transfuser.pickle for test_path target points generation
- Merge branch `carla-darwin-dataset-unification`
- Patching-up


- [ ] [Petar/lstm branch](https://gitlab.com/wingdrive/inference_node/-/commits/petar/lstm)
- Updated `carla_coords_node` to use LSTM gsp predictions.
- Updated `inference_node` to align camera and Lidar data in real time.
- Updated aim to use Interpolator and find real-time aim delayed by 1s from camera timestamp.

#### Inference:
As mentioned in transfuser section, inference is decreased by speeding-up `carla_coords_node`.


### Darwin_rosbag_decoder
Updates on [Darwin rosbag decoder](https://gitlab.com/wingdrive/darwin_rosbag_decoder/-/commits/main)

- Added Update decode_mutiple.py to decode only roundabout routes
- Updated rostopic.sh
- Scale size of carla outliers plot based on max map dimension
- Sort bags by priority in decode_multiple and update bag_dir path in rostopic.sh (to support rosbags organized in folders)
- Change additional_flags in decode_multiple.py and print total number of terminals that'll be run
- Add keep_raw_lidar and force_lidar options to rostopic.sh
- Patching-up

### Common repository
Updates on [Common repository](https://gitlab.com/wingdrive/common)

- Added cpp Trajectory Interpolator.
- Create Time and Distance trajectory interpolator

## API

---
Branch : [Petar/lstm branch](https://gitlab.com/wingdrive/inference_node/-/commits/petar/lstm)
Create/Train GSP interpolator:
```
python3 gsp_predictor_train.py --model_pth /model_ckpt/new_model/test.pt --train_dataset /model_ckpt/npi_accel_fitted_one_pred_train.pickle --val_dataset /model_ckpt/npi_accel_fitted_one_pred_val.pickle --onnx_model_pth /model_ckpt/new_model/test.onnx
```
- `--Model_pth` - Path to pre-trained model or for desired path for new model
- `--train_dataset` - Path to  thetrain dataset
- `--val_dataset` - Path to the val dataset
- `--onnx_model_pth` = Path to the desired location of ONNX model

This model should be able to predict accurately target point into the future to about 200ms.


Create training and validation datasets:
- `training_data_preprocessing.py` is added for data preprocessing for GSP Interpolator training. It requires .pickle file acquired e.g. in `carla_coords_node.py`.
This script caches training and val data for faster training and debugging.
- It accepts list of bags where it can find cached data. 


## Performance

---
- Faster `carla_coords_node`
- Better training for maneuvering leads to higher accuracy of final outputs, better lane following
- Higher accuracy achieved by syncing camera, lidar and position to the camera

## Packages

---
- Added newest GSL library for C++. This library is used for Trajectory Interpolator and Binary Search in C++.
- Built libmain.so objects for each algorithm.

## Known issues

---

- Oscillation of Twizy while taking a turn
- Exposed models
- Need for logs

<br />

<br />

<br />

<br />

<br />

# Transfuser v0.1.0

# Key Updates

---

## General

---
- Added PID controller for steering
- Added decode_multiple.py script for automated rosbag decoding
- Speed-up inference
- Add carla_coords_node
- Added noise to the target_point for better training generalization
- Fixed seeds for training for accurate recreation of training (debugging)
- Added model weight logs
- Change default original model path (paper_authors_best.pth)
- Added turns/curve annotation
- General pathing-up and updating

### Transfuser repository
Updates on [Transfuser](https://gitlab.com/wingdrive/transfuser):

- Adjust inference_node for model change where there are 4 predicted waypoints now with 500ms apart
- Fixed waypoints distance (speed)
- Added noise to the target_point for better training generalization
- Fixed seeds for training for accurate recreation of training (debugging)
- Added homography for camera tranformations (for future use)
- Add finding rigid motion transformation between 2 points clouds
- Added model weight logs
- Add model only extraction from pth file script to reduce the model file size by a factor of 3
- Change default original model path (paper_authors_best.pth)
- General pathing-up and updating

### Inference_node repository
Updates on [Inference node](https://gitlab.com/wingdrive/inference_node):

- Added PID controller for steering
- Added decode_multiple.py script for automated rosbag decoding
- Speed-up inference
- Add carla_coords_node

### Darwin_rosbag_decoder
Updates on [Darwin rosbag decoder](https://gitlab.com/wingdrive/darwin_rosbag_decoder/-/commits/main)

- Minimize rostopic.sh gnome-terminal windows as soon as they spawn
- Add option in rostopic.sh to run only last few scripts (speed-up) and run decode_multiple.py only on train/val rosbags
- Added turns/curve annotation

### Common repository
Updates on [Common repository](https://gitlab.com/wingdrive/common)

- Add GpsDuplicatesHandler
- Update trajectory interpolator2

## API

---

## Performance

---

- Inference drastically is decreased.
- Steering PID increases turning performance (but need tuning)
- Increased speed of generating data for offline testing


## Packages

---

## Known issues

---

- Pid is not tuned
- Domain Adaptation problem for edge-cases (on hold)
- Doesn't hold lane as intended, needs manuvering dataset


