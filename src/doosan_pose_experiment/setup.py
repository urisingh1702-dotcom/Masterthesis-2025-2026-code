from setuptools import find_packages, setup

package_name = 'doosan_pose_experiment'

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
    maintainer_email='urinder.singh@student.uhasselt.be',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'doosan_experiment= doosan_pose_experiment.doosan_experiment:main',
            'pub_FT_doosan = doosan_ft_interfacer.pub_FT_doosan:main',
        ],
    },
)
