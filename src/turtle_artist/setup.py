from setuptools import setup
from glob import glob
import os
package_name = 'turtle_artist'
setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        (os.path.join('share', 'turtle_artist', 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', 'turtle_artist', 'config'), glob('config/*.yaml')),
        ('share/ament_index/resource_index/packages',['resource/turtle_artist']),
        ('share/turtle_artist',['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    entry_points={
        'console_scripts': [
            'shape_server = turtle_artist.shape_server:main',
            'stats_node = turtle_artist.stats_node:main',
            'tf_broadcaster = turtle_artist.tf_broadcaster:main',
            'turtle_follower = turtle_artist.turtle_follower:main',
            'spawn_turtle = turtle_artist.spawn_turtle:main',
        ],
    },
)
