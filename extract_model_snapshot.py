import argparse
import os
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model_zip_path', type=str, required=True)
    args = parser.parse_args()

    model_snapshot_dir_path = os.path.splitext(args.model_zip_path)[0]
    shutil.unpack_archive(args.model_zip_path, model_snapshot_dir_path, 'zip')

    shutil.copy(os.path.join(model_snapshot_dir_path, 'model.onnx'),
                os.path.join(os.path.dirname(args.model_zip_path), 'model.onnx'))

    config_fps = [str(p) for p in Path(os.path.join(model_snapshot_dir_path, 'repos')).rglob('*') if os.path.isfile(p)]

    for config_fp in config_fps:
        dest_path = os.path.join('/', os.path.relpath(config_fp, model_snapshot_dir_path))
        shutil.copy(config_fp, dest_path)


if __name__ == '__main__':
    main()
