#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the frontend, generating Pdf file with selected parameters


# TODO: handle properly doublefaced cards
# TODO: xpacs
# TODO: blocks
# TODO: locale
# TODO: latest Oracle text or not
# TODO: parchment like background or not
# TODO: A4/A5/B5/B4/letter
# TODO: card density ?
# TODO: set symbols, date, type,
# TODO: card box with type, oracle, cmc, mana, rarity (with colored symbol)
# TODO: compress file
# TODO: scryfall link on images
# TODO: set logo and information on dedicated page
# TODO: footer: page nb, set, x/Y for each set, set symbol and code: "set_symbol setpage/settotalpage ???   set_logo  page/totalpage"

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################

import time
import socket

########################################################################################################################
#
# CONSTANTS
#
########################################################################################################################

# local data directory
DATA_DIR = ''
if socket.gethostname() == 'Bougainville':
    DATA_DIR = '/tmp/MTG'
elif socket.gethostname() == 'dazaralor':
    DATA_DIR = '/BIG/MTG'

########################################################################################################################
#
# FUNCTIONS
#
########################################################################################################################


