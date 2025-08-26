import os
import subprocess

BUILD_CONFIG = "Release"

DAISY_TOOLCHAIN_FILE = "_deps/libdaisy-src/cmake/toolchains/stm32h750xx.cmake"
DAISY_TOOLCHAIN_PREFIX = "C:/Program Files/DaisyToolchain"


def run_command(command, cwd):
    print(command)
    subprocess.run(command, check=True, cwd=cwd, shell=True)


def build(source_dir, build_dir):
    if not os.path.exists(build_dir):
        os.makedirs(build_dir)

    cmake_options = [
        '-G "Unix Makefiles"',
        f'-DCMAKE_TOOLCHAIN_FILE="{DAISY_TOOLCHAIN_FILE}"',
        f'-DTOOLCHAIN_PREFIX="{DAISY_TOOLCHAIN_PREFIX}"',
    ]

    generate_command = f'cmake -S "{source_dir}" -B "{build_dir}" {" ".join(cmake_options)}'
    run_command(generate_command, build_dir)

    build_command = f'cmake --build "{build_dir}" --config {BUILD_CONFIG}'
    run_command(build_command, build_dir)


def run_daisy_program(build_dir):
    input("Running the Daisy program, press enter to continue...")

    make_command = "make amp_program_dfu"
    run_command(make_command, build_dir)


def main():
    root_dir = os.path.abspath(os.path.dirname(__file__))
    build_dir = os.path.join(root_dir, "build")
    build(root_dir, build_dir)
    run_daisy_program(build_dir)


if __name__ == "__main__":
    main()
