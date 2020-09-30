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

# global data on sets
SET_DATA = ""

# turn off image download
DL_IMG = False
# local data directory
DATA_DIR = '/EXT/MTG'

# a flag to prevent IMG download (55k items, from 10 to 90 GiB depending on chosen quality
DL_IMG = True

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
        w_warn('{} |=> {} failed'.format(card_url, card_path))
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

        icon_filename = urlparse(item['icon_svg_uri']).path.split('/')[-1]
        icon_fullpath = os.path.join(DATA_DIR, 'icons', item['code'], icon_filename)

        block = ""
        if 'block' in item.keys():
            block = item['block']
        block_code = ""
        if 'block_code' in item.keys():
            block_code = item['block_code']
        parent_set_code = ""
        if 'parent_set_code' in item.keys():
            parent_set_code = item['parent_set_code']

        sets_table[item['code']] = {'name': item['name'], 'released_at': item['released_at'], 'code': item['code'],
                                    'card_count': item['card_count'], 'icon_svg_uri': item['icon_svg_uri'],
                                    'icon_fullpath': icon_fullpath, 'set_type': item['set_type'],
                                    'block': block, 'block_code': block_code,
                                    'digital': item['digital'], 'parent_set_code': parent_set_code}

        set_str = "Set {}, released {}, code {}, #cards {}".format(item['name'], item['released_at'], item['code'],
                                                                   str(item['card_count']))

        w_debug("{}".format(set_str))
    sets_table['total_card_count'] = total_card_count_from_global
    sets_table['total_set_count'] = total_set_count
    # w_info("get_sets: Total card count is {}, number of sets {}".format(total_card_count_from_global, total_set_count))

    set_file_path = os.path.join(DATA_DIR, 'metadata', 'all_sets.json')
    with open(set_file_path, "w") as set_file:
        w_debug("Writing file {}".format(set_file_path))
        json.dump(sets_table, set_file)
    return sets_table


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
    bulk_file_path = os.path.join(DATA_DIR, 'metadata', "bulk_default_cards.json")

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
    all_cards_data = {}
    rejects = {}
    sets_data = get_sets()
    sets_list = sets_data.keys()
    dfc = []

    for s in sets_list:
        all_cards_data[s] = []
        rejects[s] = []


    # modifying the list with a little hack for dfc
    cards_to_add = []
    for card in bulk_data:
        set_code = card['set'].lower()
        double_faces_layouts = ['art_series', 'double_faced_token', 'modal_dfc', 'transform']
        # So we are going to do extra work for some cards that has 2 faces one way or another
        if card['layout'] in double_faces_layouts:
            if 'card_faces' not in card.keys():
                w_error(
                    "Card {}/{} from set {} misses property card_faces".format(card['collector_number'], card['name'], card['set']))
            else:
                w_debug("Card {}/{} in set {} is a double faced".format(card['collector_number'], card['name'],
                                                                        card['set']))
                nb_faces = len(card['card_faces'])
                if nb_faces == 2:
                    w_debug("Card {} from set {} has {} faces".format(card['name'], set_code, nb_faces))
                else:
                    w_warn("Card {} from set {} has {} faces".format(card['name'], set_code, nb_faces))

                # So, for card that have two faces:
                coll_num = card['collector_number']

                card_face_A = card.copy()
                card_face_A['collector_number'] = str(coll_num) + 'a'
                card_face_A['image_uris'] = card['card_faces'][0]['image_uris']
                card_face_A['name'] = card['card_faces'][0]['name']

                card_face_B = card.copy()
                card_face_B['collector_number'] = str(coll_num) + 'b'
                card_face_B['image_uris'] = card['card_faces'][1]['image_uris']
                card_face_B['name'] = card['card_faces'][0]['name']

                card['todelete'] = True
                cards_to_add.append(dict(card_face_A))
                cards_to_add.append(dict(card_face_B))
        else:
            card['todelete'] = False

    w_info('Adding {} card faces from dfc/art_series/tokens/transform'.format(len(cards_to_add)))
    bulk_data_with_dfc = [dict(x) for x in bulk_data if not x['todelete']]
    bulk_data_with_dfc.extend(cards_to_add)

    card_count = 0
    for card in bulk_data_with_dfc:
        card_count = card_count + 1
        card_data = {}
        print(str(card_count) + ' ', end='')
        if card_count >= 55349:
            pprint.pprint(card)
        set_code = card['set'].lower()

        all_props = True
        for prop in ['name', 'lang', 'released_at', 'layout', 'mana_cost', 'cmc', 'type_line',
                     'oracle_text', 'colors', 'set', 'set_name', 'set_type', 'collector_number', 'rarity', 'artist',
                     'frame', 'scryfall_uri']:
            if prop in card.keys():
                card_data[prop] = card[prop]
            else:
                all_props = False
                w_debug("Card {}/{} from set {} misses property {}".format(card['collector_number'], card['name'],
                                                                           card['set'], prop))
                card_data[prop] = None

        # card imagery download
        best_qual_img_url = 'None'
        if 'image_uris' in card.keys():
            for quality in reversed(IMG_QUALITY):
                if quality in card['image_uris']:
                    best_qual_img_url = card['image_uris'][quality]

            card_img_extension = os.path.splitext(urlparse(best_qual_img_url).path.split('/')[-1])[1]

            if best_qual_img_url != 'None':
                card_data['image_url'] = best_qual_img_url
                card_file_path = os.path.join(DATA_DIR, 'sets', card['set'],
                                              card['collector_number'] + card_img_extension)
                card_data['image_file_path'] = card_file_path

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


# temp sub, to verify a hunch I had about some card layouts
def rejects_intuition(rej_data):
    reject_cat = {}
    for card_set in rej_data.keys():
        for card in rej_data[card_set]:
            w_debug(
                "Set {} card {}:{} type {}".format(card_set, card['collector_number'], card['name'], card['layout']))
            print("|".join([card_set, card['collector_number'], card['name'], card['layout']]))


# Sub made to download every image (about 55k for about 85 GiB in max quality)
def download_images(data):
    for card_set in data.keys():
        card_dir = os.path.join(DATA_DIR, 'sets', card_set)
        if not os.path.exists(card_dir):
            w_debug("Creating path {}".format(card_dir))
            os.makedirs(card_dir)
        for card in data[card_set]:
            try:
                if 'image_url' not in card.keys():
                    w_warn("Card {}:{}/{} lacks property 'image_url'".format(card_set, card['collector_number'],
                                                                             card['name']))
                    continue
                if 'image_file_path' not in card.keys():
                    w_warn("Card {}:{}/{} lacks property 'image_file_path'".format(card_set, card['collector_number'],
                                                                                   card['name']))
                    continue
                card_path = card['image_file_path']
                card_url = card['image_url']
                if not card_path or not card_url:
                    w_warn("missing data for card")
                    continue
                w_info('_Trying to retrieve {} to store it in {}'.format(card_url, card_path))

                # Warning, this line may cause problems some day, I'll add a switch later
                if not os.path.exists(card_path):
                    r = requests.get(card_url, allow_redirects=True)
                    open(card_path, 'wb').write(r.content)
                else:
                    w_info('Card {} from set {} already has an associated image downloaded in {}'.format(card['name'], card['set'], card_path))

            except Exception as e:
                w_crit(e)
                pprint.pprint(card)
                w_warn('{} |=> {} failed'.format(card_url, card_path))
                w_warn("Request to retrieve image failed")
                return False


# This sub parses the set file to retrieve set icons
def download_icons(setdata):
    nbdl = 0
    for cset in setdata.keys():
        if not isinstance(setdata[cset], dict):
            w_warn("{} is not a dict".format(cset))
            continue
        one_set = setdata[cset]
        icon_dir = os.path.join(DATA_DIR, 'icons', one_set['code'])
        if not os.path.exists(icon_dir):
            w_info("Creating path {}".format(icon_dir))
            os.makedirs(icon_dir)
        if 'icon_svg_uri' not in one_set.keys():
            w_warn("Set {} lacks icon".format(one_set['name']))
            continue
        try:
            icon_url = one_set['icon_svg_uri']
            icon_filename = urlparse(icon_url).path.split('/')[-1]
            icon_full_path = os.path.join(icon_dir, icon_filename)
            w_info('Trying to retrieve {} to store it in {}'.format(icon_url, icon_full_path))
            r = requests.get(icon_url, allow_redirects=True)
            open(icon_full_path, 'wb').write(r.content)
            nbdl = nbdl + 1
        except Exception as e:
            w_crit(e)
            w_crit(cset)
            pprint.pprint(one_set)
            w_warn('{} |=> {} failed'.format(icon_url, icon_full_path))
            w_warn("Request to retrieve icon failed")
            return False
    w_crit("Has downloaded {} icons".format(nbdl))


# quite self-explanatory
def main():
    for subdir in ['icons', 'fonts', 'metadata', 'sets', 'conv']:
        subpath = os.path.join(DATA_DIR, subdir)
        if not os.path.exists(subpath):
            os.mkdir(subpath)

    # rejects_file_path = os.path.join(DATA_DIR, 'rejects.json')
    # with open(rejects_file_path, "w") as rejects_file:
    #     w_debug("Writing file {}".format(rejects_file_path))
    #     json.dump(res['rejects'], rejects_file)

    # res = get_all_cards_from_bulk()
    # cards_file_path = os.path.join(DATA_DIR, 'metadata', 'all_cards_by_sets.json')
    # with open(cards_file_path, "w") as cards_file:
    #     w_debug("Writing file {}".format(cards_file_path))
    #     json.dump(res['all'], cards_file)

    # I need a set_code/set_name/release_date/card_count file
    set_data = get_sets()
    set_order_path = os.path.join(DATA_DIR, 'metadata', 'set_order.csv')

    # with open(set_order_path, "w") as fh:
    #     for se in set_data.keys():
    #         s = set_data[se]
    #         if not isinstance(s, dict):
    #             w_warn("skipping {} that's not a dict".format(s))
    #             continue
    #         set_str = ','.join([str(x) for x in list([s['code'], s['released_at'], s['card_count']])]) + '\n'
    #         print(set_str)
    #         fh.write(set_str)

    # if DL_IMG:
    #     w_info("Beginning image downloads")
    #     download_images(res['all'])
    # set_data = get_sets()
    # download_icons(set_data)


main()
