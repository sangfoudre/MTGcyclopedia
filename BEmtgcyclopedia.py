#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the backend, gathering data from scryfall.

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################
import os
import sys
import json
import time
import socket
import urllib
import inspect
import requests
from urllib.parse import urlparse


########################################################################################################################
#
# CONSTANTS
#
########################################################################################################################

# Main API entry point
SCRYFALL_URL = "https://api.scryfall.com"

# debug messages won't print if False
LOG_DEBUG = False

# card imagery priority
IMG_QUALITY = ["normal", "large", "png"]

# turn off image download
DL_IMG = False

# global data on sets
SET_DATA = ""

# local data directory
DATA_DIR = '/EXT/MTG'


########################################################################################################################
#
# COMMON UNCTIONS
#
########################################################################################################################

# inspired by a snippet of code from Blender
class logcolor:
    DEBUG = "\033[96m"  # LightCyan
    INFO = "\033[34m"  # Blue
    WARN = '\033[33m'  # Yellow
    ERROR = '\033[1m\033[31m'  # Red + Bold
    CRIT = '\033[7m\033[31m'  # Red + Reversed
    END = '\033[0m'  # Finishing syntax opened by color codes


# debug message
def w_debug(msg):
    if LOG_DEBUG:
        caller_sub = inspect.stack()[1].function
        print(f"DEBUG: {caller_sub}()# {msg}")


# info message
def w_info(msg):
    caller_sub = inspect.stack()[1].function
    print(f"{logcolor.INFO}INFO:  {caller_sub}()# {msg}{logcolor.END}")


# warning message
def w_warn(msg):
    caller_sub = inspect.stack()[1].function
    print(f"{logcolor.WARN}WARN:  {caller_sub}()# {msg}{logcolor.END}")


# error message
def w_error(msg):
    caller_sub = inspect.stack()[1].function
    print(f"{logcolor.ERROR}ERROR: {caller_sub}()# {msg}{logcolor.END}")


# crit message
def w_crit(msg):
    caller_sub = inspect.stack()[1].function
    print(f"{logcolor.CRIT}CRIT:  {caller_sub}()# {msg}{logcolor.END}")


# extract server address from url
def add_from_url(url):
    if not ("https://" in url):
        w_warn(f"No url given in the function '{url}'")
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
        w_error("Server {} is not available".format(addr))
        return False


# get function
def get_request(url, params):
    if not check_server_availability(SCRYFALL_URL):
        w_warn("API server '" + SCRYFALL_URL + "' is not reachable")
        sys.exit(1)
    else:
        w_debug("API server can be reached")
        w_debug("Request will be " + url)
        try:
            if params:
                response = requests.get(url, params=params)
            else:
                response = requests.get(url)
        except requests.exceptions.RequestException as e:
            w_warn("Request failed with " + str(e))
            sys.exit(1)
        if response.status_code != 200:
            w_warn("Request {} failed, code wasn't 200 but {}".format(url, response.status_code))
            return False
        w_debug("Response from API server obtained")
        w_debug("{}".format(response))
        return response.json()


# private sub to wget an image
def __write_card_img(card_url, card_path):
    card_dir = os.path.dirname(card_path)
    if not os.path.exists(card_dir):
        w_debug("Creating path {}".format(card_dir))
        os.makedirs(card_dir)
    try:
        w_debug('_Trying to retrieve {} to store it in {}'.format(card_url, card_path))
        urllib.request.urlretrieve(card_url, card_path)
    except:
        w_warn("Request to retrieve image failed")
        return False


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
    bulk_desc_data = get_request("https://api.scryfall.com/bulk-data", None)
    if not isinstance(bulk_desc_data, dict):
        w_warn("Didn't have proper reply")
        sys.exit(1)
    for item in bulk_desc_data['data']:
        prnt_str = item['name'] + " " + item['download_uri']
        w_debug(prnt_str)
    return bulk_desc_data['data']


# We gather json file with bulk data, these files are 100 MB+
def get_bulk_data():
    # bulk descriptors give an uri for multiple files with variously exhaustive content
    bulk_file_path = os.path.join(DATA_DIR, "bulk_default_cards.json")

    if not os.path.exists(bulk_file_path) or (time.time() - os.path.getctime(bulk_file_path) > 86400):
        w_info("Bulk data doesn't exist or is too old")
        bd = get_bulk_descriptors()
        for b in bd:
            if b['type'] == 'default_cards':
                dl_uri = b['download_uri']
                w_warn("Found our bulk, it's located at {}".format(dl_uri))
                try:
                    w_debug('Trying to retrieve {} to store it in {}'.format(dl_uri, bulk_file_path))
                    urllib.request.urlretrieve(dl_uri, bulk_file_path)
                except:
                    w_warn("Request to retrieve bulk json file failed")
                    return False
    else:
        w_info("Bulk data already exists and is younger than 1 day")

    # We now are sure that we have a bulk file younger than 1 day
    w_warn("Loading heavy file {}".format(bulk_file_path))
    default_cards_bulk_data = json.loads(open(bulk_file_path, "r").read())
    w_info("Bulk file has {} card references".format(len(default_cards_bulk_data)))
    return default_cards_bulk_data


# Transform the heavy data into more digestible ones
def get_all_cards_from_bulk():
    bulk_data = get_bulk_data()
    sets_data = get_sets()
    sets_list = sets_data.keys()
    all_cards_data = {}
    rejects = {}

    for s in sets_list:
        all_cards_data[s] = []
        rejects[s] = []

    card_count = 0
    for card in bulk_data:
        card_count = card_count + 1
        card_data = {}

        # So we are going to do extra work for some cards that has 2 faces one way or another
        double_faces_layouts = ['adventure', 'art_series', 'double_faced_token', 'flip', 'modal_dfc', 'split',
                                'transform']
        if card['layout'] in double_faces_layouts:
            if 'card_faces' not in card.keys():
                w_error(
                    "Card {}/{} from set {} misses property card_faces".format(card['collector_number'], card['name'],
                                                                               card['set']))
            else:
                w_info("Card {}/{} in set {} is a double faced".format(card['collector_number'], card['name'],
                                                                       card['set']))

        # TODO: We still need to fetch extra properties for these cards

        all_props = True
        for prop in ['name', 'lang', 'released_at', 'layout', 'image_uris', 'mana_cost', 'cmc', 'type_line',
                     'oracle_text', 'colors', 'set', 'set_name', 'set_type', 'collector_number', 'rarity', 'artist',
                     'frame']:
            if prop in card.keys():
                card_data[prop] = card[prop]
            else:
                all_props = False
                w_debug("Card {}/{} from set {} misses property {}".format(card['collector_number'], card['name'],
                                                                           card['set'], prop))
                card_data[prop] = None

        # card imagery download
        card_img_extension = 'png'
        if best_qual_img_url != 'png':
            card_img_extension = 'jpg'
            w_debug("Card {} doesn't have best image quality".format(card['name']))
        card_file_path = None
        if best_qual_img_url != 'None':
            if DL_IMG:
                __write_card_img(best_qual_img_url, card_file_path)
            if write_to_disk:
                card_file_path = os.path.join(DATA_DIR, card['set'],
                                              card['collector_number'] + '.' + card_img_extension)
                card_data['img_file_path'] = card_file_path

        set_code = card['set'].lower()
        all_cards_data[set_code].append(card_data)
        if not all_props:
            rejects[set_code].append(card_data)
    w_info("Processed {} cards".format(card_count))

    reject_count = 0
    rejects_without_null = {}
    for s in rejects.keys():
        if len(rejects[s]) != 0:
            reject_count = reject_count + len(rejects[s])
            rejects_without_null[s] = rejects[s]

    w_info("Rejects count is {}".format(reject_count))
    return {'all': all_cards_data, 'rejects': rejects_without_null}


def rejects_intuition(rej_data):
    reject_cat = {}
    for card_set in rej_data.keys():
        for card in rej_data[card_set]:
            w_debug(
                "Set {} card {}:{} type {}".format(card_set, card['collector_number'], card['name'], card['layout']))
            print("|".join([card_set, card['collector_number'], card['name'], card['layout']]))


def main():
    res = get_all_cards_from_bulk()
    rejects_file_path = os.path.join(DATA_DIR, 'rejects.json')
    with open(rejects_file_path, "w") as rejects_file:
        w_debug("Writing file {}".format(rejects_file_path))
        json.dump(res['rejects'], rejects_file)

    cards_file_path = os.path.join(DATA_DIR, 'all_cards_by_sets.json')
    with open(cards_file_path, "w") as cards_file:
        w_debug("Writing file {}".format(cards_file_path))
        json.dump(res['all'], cards_file)

    # rejects_intuition(res['rejects'])


main()
