#!/usr/bin/env python
# -*- coding: utf-8 -*-

# file description
# This script crawls into a MTG/%set_code tree and convert png files to jpg with 75% zip compression
# files lose 90% of their size
# TODO: 


#
# IMPORTS
#
import os
import glob
from wand.image import Image


#
# CONSTANTS
#
DATA_DIR = '/EXT/MTG'


#
# COMMON FUNCTIONS
#


#
# SPECIFIC FUNCTIONS
#


#
# MAIN
#

IMG_DIR = os.path.join(DATA_DIR, 'sets')
CONV_DIR = os.path.join(DATA_DIR, 'conv')

file_count = len(glob.glob(IMG_DIR + '/*/*'))
file_idx = 1
for root, dirs, files in os.walk(IMG_DIR):
    for name in files:

        set_dir = os.path.split(root)[-1]
        src_img_path = os.path.join(root, name)
        des_img_path = os.path.join(CONV_DIR, set_dir, os.path.splitext(name)[0] + '.jpg')
        if not os.path.exists(os.path.dirname(des_img_path)):
            os.makedirs(os.path.dirname(des_img_path))
        print("{}/{}: {} -> {}".format(file_idx, file_count, src_img_path, des_img_path))
        file_idx = file_idx + 1
        with Image(filename=src_img_path) as img:
            img.format = 'jpeg'
            img.compression_quality = 75
            img.compression = 'zip'
            img.save(filename=des_img_path)
