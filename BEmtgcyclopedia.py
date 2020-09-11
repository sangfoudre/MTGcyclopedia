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
IMG_QUALITY = ["normal", "large", "png"]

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


total_card_count = 0


# Get all sets with their properties
def get_sets():
    global total_card_count
    total_set_count = 0
    sets_data = get_request("https://api.scryfall.com/sets")

    if not isinstance(sets_data, dict):
        w_warn("get_sets didn't have proper reply")
        return False

    sets_table = {}
    # header = ["Set name", "Release date", "Code", "Card count"]
    for item in sets_data['data']:
        total_card_count = total_card_count + item['card_count']
        total_set_count = total_set_count + 1

        sets_table[item['name']] = {'name': item['name'], 'released_at': item['released_at'], 'code': item['code'], 'card_count': item['card_count']}
        set_str = "Set {}, released {}, code {}, #cards {}".format(item['name'], item['released_at'], item['code'], str(item['card_count']))

        print(set_str)
    sets_table['total_card_count'] = total_card_count
    sets_table['total_set_count'] = total_set_count
    print("Total card count is {}, number of sets {}".format(total_card_count, total_set_count))
    return sets_table

# Get all cards from a specific set
def get_set_cards(set_code):
    req_url = SCRYFALL_URL + "/cards/search?order=set&q=set:" + set_code
    card_data = get_request(req_url)
    if not isinstance(card_data, dict):
        w_warn("get_set_cards didn't have proper reply")
        return False
    set_cards_data = {}
    # HEADER = ["Card name", "#", "Rarity", "Image", "Oracle Text"]
    retrieved_card_count = length(card_data['data'])
    known_card_count = SET_DATA{}
    for item in card_data['data']:
        best_qual_img_url = 'None'
        for quality in IMG_QUALITY:
            if quality in item['image_uris']:
                best_qual_img_url = item['image_uris'][quality]
        if best_qual_img_url != 'png':
            w_warn("Card {} doesn't have best image quality".format(item['name']))
        set_cards_data[item['name']] = ['name': item['name'], item['collector_number'], item['rarity'], best_qual_img_url, item['oracle_text']]

    print(set_cards_data)


# I get around 55012 cards with 607 sets
SET_DATA = get_sets()



get_set_cards('5ED')

