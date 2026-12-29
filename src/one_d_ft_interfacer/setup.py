from setuptools import find_packages, setup

package_name = 'one_d_ft_interfacer'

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
            'admittance_control = one_d_ft_interfacer.admittance_control:main',
            'state_integrator = one_d_ft_interfacer.state_integrator:main',
            'data_to_array = one_d_ft_interfacer.data_to_array:main', 
        ],
    },
)
