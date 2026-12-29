from setuptools import find_packages, setup

package_name = 'doosan_ft_interfacer'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='urinder',
    maintainer_email='urinder@todo.todo',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
    'console_scripts': [
        'pub_FT_doosan = doosan_ft_interfacer.pub_FT_doosan:main',
        'subscriber_test = doosan_ft_interfacer.subscriber_test:main',
        'bag_to_text = doosan_ft_interfacer.bag_to_text:main',
        'admittance_control = doosan_ft_interfacer.admittance_control:main',
        'data_to_array = doosan_ft_interfacer.data_to_array:main',
        'pub_wheel_vel = doosan_ft_interfacer.pub_wheel_vel:main',
        ],
    },
)
