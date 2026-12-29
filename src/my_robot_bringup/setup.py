from setuptools import find_packages, setup

package_name = 'my_robot_bringup'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),

        ('share/' + package_name, ['package.xml']),

        ('share/' + package_name + '/launch',
            ['launch/robot_launch.py']),

        ('share/' + package_name + '/config',
            ['config/params.yaml']),

        ('share/' + package_name + '/config',
            ['config/plotjuggler_layout.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='urinder',
    maintainer_email='urinder@todo.todo',
    description='Robot bringup package',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
