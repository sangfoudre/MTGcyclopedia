#!/usr/bin/env python
# -*- coding: utf-8 -*-

# file description
# TODO: 


#
# IMPORTS
#
import os
import re
import glob
import pprint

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

COL_NUM_EXCEPTIONS = []
IMG_DIR = os.path.join(DATA_DIR, 'sets')
file_count = len(glob.glob(IMG_DIR + '/*/*'))
file_idx = 1
for root, dirs, files in os.walk(IMG_DIR):
    for name in files:
        if not file_idx % 100:
            print("Checking file #{}/{}".format(file_idx, file_count))
        file_idx = file_idx + 1
        file_name = os.path.splitext(name)[0]
        pattern = '^\d+$'
        if not re.match(pattern, file_name):
            if not file_name in COL_NUM_EXCEPTIONS:
                COL_NUM_EXCEPTIONS.append(file_name)

with open('/EXT/MTG/nonnumcn.txt', "w") as fh:
    for i in sorted(COL_NUM_EXCEPTIONS):
        fh.write(str(i) + '\n')


