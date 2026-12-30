#!/usr/bin/env python
# Copyright (c) 2017 Joshua Henderson <digitalpeer@digitalpeer.com>
#
# SPDX-License-Identifier: GPL-3.0
# coding=utf-8
import os
import sys
from setuptools import setup, find_packages
from setuptools.command.sdist import sdist as _sdist
import subprocess
import codecs
from dittohunt.version import __version__

class sdist(_sdist):
    def run(self):
        try:
            subprocess.check_call('make')
        except subprocess.CalledProcessError as e:
            raise SystemExit(e)
        _sdist.run(self)

with codecs.open('README.md', encoding='utf-8') as f:
    README = f.read()

with codecs.open('CHANGES.rst', encoding='utf-8') as f:
    CHANGES = f.read()

# The generated Qt resource module (dittohunt/dittohunt_rc.py) is not tracked in
# git; build it on demand so that source builds (pip install git+..., sdist,
# wheel) work out of the box. Requires pyrcc5, which ships with PyQt5.
_rc_path = os.path.join("dittohunt", "dittohunt_rc.py")
if not os.path.exists(_rc_path):
    try:
        subprocess.check_call(["make", _rc_path])
    except (subprocess.CalledProcessError, OSError) as exc:
        raise SystemExit(
            "Could not generate %s (needs pyrcc5 from PyQt5): %s"
            % (_rc_path, exc))

setup(
    name='dittohunt',
    version=__version__,
    author='Joshua Henderson',
    author_email='digitalpeer@digitalpeer.com',
    url='https://github.com/digitalpeer/dittohunt',
    download_url='https://github.com/digitalpeer/dittohunt/zipball/master',
    description='A duplicate file finder, previewer, and deleter.',
    long_description=README + '\n\n' + CHANGES,
    long_description_content_type='text/markdown',
    packages=find_packages(),
    include_package_data=True,
    package_data={
        '': ['*.txt', '*.rst', '*.md', '*.ui', '*.qrc', '*.png', '*.ico'],
    },
    entry_points={
        'gui_scripts': [
            'dittohunt = dittohunt.dittohunt:main',
        ]
    },
    install_requires=['humanize>=4.0'],
    python_requires='>=3.8',
    extras_require={'qt': ['PyQt5>=5.15']},
    keywords='file find duplicate',
    classifiers=['Development Status :: 3 - Alpha',
                 'Environment :: X11 Applications :: Qt',
                 'Natural Language :: English',
                 'Operating System :: OS Independent',
                 'Programming Language :: Python :: 3',
                 'Programming Language :: Python :: 3.8',
                 'Programming Language :: Python :: 3.9',
                 'Programming Language :: Python :: 3.10',
                 'Programming Language :: Python :: 3.11',
                 'Programming Language :: Python :: 3.12',
                 'License :: OSI Approved :: GNU General Public License v3 (GPLv3)',
                 'Topic :: Desktop Environment :: File Managers',
                 'Topic :: System :: Filesystems',
                 'Topic :: Utilities',
                 'Intended Audience :: End Users/Desktop',
                 'Intended Audience :: Information Technology',
                 'Intended Audience :: Science/Research',
    ],
    cmdclass={'sdist': sdist},
)
