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
import pprint
import socket
import inspect
import requests
import urllib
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


total_card_count_from_global = 0


# Get all sets with their properties
def get_sets():
    global total_card_count_from_global
    total_set_count = 0
    sets_data = get_request("https://api.scryfall.com/sets", '')

    if not isinstance(sets_data, dict):
        w_warn("No proper reply from request execution")
        return False

    sets_table = {}
    # header = ["Set name", "Release date", "Code", "Card count"]
    for item in sets_data['data']:
        total_card_count_from_global = total_card_count_from_global + item['card_count']
        total_set_count = total_set_count + 1

        sets_table[item['code']] = {'name': item['name'], 'released_at': item['released_at'], 'code': item['code'],
                                    'card_count': item['card_count']}
        set_str = "Set {}, released {}, code {}, #cards {}".format(item['name'], item['released_at'], item['code'],
                                                                   str(item['card_count']))

        w_debug("{}".format(set_str))
    sets_table['total_card_count'] = total_card_count_from_global
    sets_table['total_set_count'] = total_set_count
    # w_info("get_sets: Total card count is {}, number of sets {}".format(total_card_count_from_global, total_set_count))

    set_file_path = os.path.join(DATA_DIR, 'allsets.json')
    with open(set_file_path, "w") as set_file:
        w_debug("Writing file {}".format(set_file_path))
        json.dump(sets_table, set_file)
    return sets_table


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


# Get all cards from a specific set
def get_set_cards(set_code, write_to_disk=False):
    set_code = set_code.lower()
    card_data = []
    has_more = True
    page_number = 1
    while has_more:
        w_debug("Fetching page {} for set {}".format(page_number, set_code))
        # I had to recheck the doc twice to get EVERY card from sets, I think I did it
        req_params = {'q': 'set:' + set_code, 'page': page_number, 'order': 'set', 'unique': 'prints',
                      'include_variations': True, 'include_extras': True}
        req_url = SCRYFALL_URL + '/cards/search'
        data = get_request(req_url, req_params)
        if not isinstance(data, dict):
            w_warn("No proper reply from request")
            return False
        if data['has_more']:
            has_more = True
            page_number = page_number + 1
        else:
            has_more = False
        card_data = card_data + data['data']
        w_debug("Card_data length is {}".format(len(card_data)))

    # HEADER = ["Card name", "#", "Rarity", "Image", "Oracle Text"]
    retrieved_card_count = len(card_data)
    global SET_DATA
    known_card_count = SET_DATA[set_code]['card_count']

    if retrieved_card_count != known_card_count:
        w_warn(
            "Set {} has a discrepancy between known card count {} and computed one {}".format(set_code,
                                                                                              known_card_count,
                                                                                              retrieved_card_count))
    set_cards_data = {}
    missing_images = []
    for item in card_data:
        w_debug("Iterating on set {} card {}".format(set_code, item['name']))
        best_qual_img_url = 'None'
        #### We have an issue on znr set with dfc modal cards !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        if 'image_uris' not in item.keys():
            missing_images.append(item['collector_number'])
            print(missing_images)
            w_warn("NO IMG FOUND set {} card {}, might be a dfc".format(set_code, item['name']))
        else:
            for quality in IMG_QUALITY:
                if quality in item['image_uris']:
                    best_qual_img_url = item['image_uris'][quality]

        card_img_extension = 'png'
        if best_qual_img_url != 'png':
            card_img_extension = 'jpg'
            w_debug("Card {} doesn't have best image quality".format(item['name']))
        oracle = ""
        if 'oracle_text' in item.keys():
            oracle = item['oracle_text']

        card_file_path = None
        if best_qual_img_url != 'None':
            if DL_IMG:
                __write_card_img(best_qual_img_url, card_file_path)
            if write_to_disk:
                card_file_path = os.path.join(DATA_DIR, set_code, item['collector_number'] + '.' + card_img_extension)

        set_cards_data[item['name']] = {'name': item['name'], 'number': item['collector_number'],
                                        'rarity': item['rarity'], 'img': best_qual_img_url,
                                        'oracle': oracle, 'disk_img_path': card_file_path}
    if len(missing_images):
        missing_data = {set_code: missing_images}
        global set_errors
        set_errors['images'].append(missing_data)

    w_debug("{}".format(set_cards_data))
    if write_to_disk:
        set_file_path = os.path.join(DATA_DIR, set_code + '.json')
        with open(set_file_path, "w") as set_file:
            w_debug("Writing file {}".format(set_file_path))
            json.dump(set_cards_data, set_file)

    return set_cards_data


set_errors = {}


# old main, now a first sub to get every card.
def get_all_cards():
    # I get around 55012 cards with 607 sets
    set_data = get_sets()
    global set_errors
    set_errors = {'images': [], 'card_count': [], 'missing': []}
    total_card_count_from_sets = 0
    set_iter = 0
    for set in set_data.keys():
        set_iter = set_iter + 1
        if not set_iter % 10:
            w_info("Iterating set {} / {}".format(set_iter, len(SET_DATA)))
        if isinstance(set_data[set], dict):
            w_debug("SET IS {}".format(set))
            sc = get_set_cards(set, True)
            if not sc:
                set_errors['missing'].append(set)
                w_warn("Bad response for set {}".format(set))
                continue
            comp_card_count = len(sc)
            bulk_card_count = set_data[set]['card_count']
            are_equals = comp_card_count == bulk_card_count
            if not are_equals:
                set_errors['card_count'].append(
                    {'set_code': set, 'comp_card_count': comp_card_count, 'bulk_card_count': bulk_card_count})
                w_warn('Set {} has a computed card count of {}, bulk data said {}, this is {}'.format(set,
                                                                                                      comp_card_count,
                                                                                                      bulk_card_count,
                                                                                                      are_equals))
            total_card_count_from_sets = total_card_count_from_sets + comp_card_count

    w_warn("We computed a total card count {}, bulk data said {}".format(total_card_count_from_sets,
                                                                         total_card_count_from_global))

    pprint.pprint(set_errors)
    errors_file_path = os.path.join(DATA_DIR, 'errors.json')
    with open(errors_file_path, "w") as error_file:
        w_debug("Writing file {}".format(errors_file_path))
        json.dump(set_errors, error_file)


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
                w_error("Card {}/{} from set {} misses property card_faces".format(card['collector_number'], card['name'], card['set']))
            else:
                w_info("Card {}/{} in set {} is a double faced".format(card['collector_number'], card['name'], card['set']))


        all_props = True
        for prop in ['name', 'lang', 'released_at', 'layout', 'image_uris', 'mana_cost', 'cmc', 'type_line',
                     'oracle_text', 'colors', 'set', 'set_name', 'set_type', 'collector_number', 'rarity', 'artist',
                     'frame']:
            if prop in card.keys():
                card_data[prop] = card[prop]
            else:
                all_props = False
                w_debug("Card {}/{} from set {} misses property {}".format(card['collector_number'], card['name'], card['set'], prop))
                card_data[prop] = None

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
            w_debug("Set {} card {}:{} type {}".format(card_set, card['collector_number'], card['name'], card['layout']))
            print("|".join([card_set, card['collector_number'], card['name'], card['layout']]))

def main():
    res = get_all_cards_from_bulk()
    rejects_file_path = os.path.join(DATA_DIR, 'rejects.json')
    with open(rejects_file_path, "w") as rejects_file:
        w_debug("Writing file {}".format(rejects_file_path))
        json.dump(res['rejects'], rejects_file)
    # rejects_intuition(res['rejects'])

main()
