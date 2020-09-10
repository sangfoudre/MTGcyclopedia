#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the backend, gathering data from scryfall.

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################
import sys
import json
import time
import pprint
import socket
import requests
from urllib.parse import urlparse


########################################################################################################################
#
# CONSTANTS
#
########################################################################################################################
SCRYFALL_URL = "https://api.scryfall.com"

# we're asked to wait 50-100 ms between 2 requests
STAGGER_DELAY = "0.1"

# debug messages won't print if False
LOG_DEBUG = True

# card imagery priority
IMG_QUALITY = ["png", "large", "normal"]

########################################################################################################################
#
# COMMON FUNCTIONS
#
########################################################################################################################
# debug message
def w_debug(msg):
    if not LOG_DEBUG:
        print("DEBUG: {}".format(msg))


# warning message
def w_warn(msg):
    print("WARN:  {}".format(msg))


# extract server address from url
def add_from_url(url):
    if not ("https://" in url):
        return False
    else:
        p = urlparse(url)
        return p.netloc


# check if server answers and HTTPS port is open
def check_server_availability(addr):
    if "http" in addr:
        addr = add_from_url(addr)

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # noinspection PyBroadException
    try:
        s.connect((addr, 443))
        s.shutdown(2)
        return True
    except:
        return False


# get function
def get_request(url):
    w_debug("get_request received " + url)

    if not check_server_availability(SCRYFALL_URL):
        w_warn("API server '" + SCRYFALL_URL + "' is not reachable")
        sys.exit(1)
    else:
        w_debug("API server can be reached")
        w_debug("Request will be " + url)
        try:
            response = requests.get(url)
        except requests.exceptions.RequestException as e:
            w_warn("Request failed with " + str(e))
            sys.exit(1)
        if response.status_code != 200:
            w_warn("Request failed, code wasn't 200")
            return False
        w_debug("Response from API server obtained")
        w_debug(response)
        return response.json()


def get_dict_values(data_dict, def_value, keys_array):
    if not isinstance(data_dict, dict):
        return False
    if not isinstance(keys_array, list):
        return False
    else:
        for k in keys_array:
            ret_array = []
            if k not in data_dict.keys():
                ret_array.append(def_value)
            else:
                ret_array.append(data_dict[k])
    return ret_array

########################################################################################################################
#
# MAIN
#
########################################################################################################################
# So we get bulk files descriptor
# we extract "name": "All Cards" and its download_uri
# we download the json file
# open and load it
# large file is made of an array of 55k cards with 58 properties
# think about doubleface cards!


# Fetch list of json files containing cards
def get_bulk_descriptors():
    bulk_desc_data = get_request("https://api.scryfall.com/bulk-data")
    if not isinstance(bulk_desc_data, dict):
        w_warn("get_bulk_descriptors didn't have proper reply")
        sys.exit(1)
    for item in bulk_desc_data['data']:
        prnt_str = item['name'] + " " + item['download_uri']
        print(prnt_str)
    #pprint.pprint(bulk_desc_data)
    return bulk_desc_data['data']


# Get all sets with their properties
def get_sets():
    total_card_count = 0
    total_set_count = 0
    sets_data = get_request("https://api.scryfall.com/sets")

    if not isinstance(sets_data, dict):
        w_warn("get_sets didn't have proper reply")

    sets_table = []
    for item in sets_data['data']:
        total_card_count = total_card_count + item['card_count']
        total_set_count = total_set_count + 1
        item_data = [item['name'], item['released_at'], item['code'], str(item['card_count'])]
        sets_table.append(item_data)
        set_str = "Set {}, released {}, code {}, #cards {}".format(item['name'], item['released_at'], item['code'], str(item['card_count']))

        print(set_str)
    #pprint.pprint(sets_data)
    print("Total card count is {}, number of sets {}".format(total_card_count, total_set_count))

# I get around 55012 cards with 607 sets
get_sets()
