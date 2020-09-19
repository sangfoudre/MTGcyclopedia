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

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################

import fpdf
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
# FUNCTIONS1
#
########################################################################################################################

from fpdf import FPDF

#pdf = FPDF()
# formats in A4, A3, letter, legal and A5
pdf = FPDF(orientation='P', unit='mm', format='A4')


tstamp = time.strftime('%Y%m%d%H%M%S')
pdf = FPDF()
pdf.add_page()
image_path = '/tmp/MTG/ath/1.png'
pdf.image(image_path, x=10, y=8, w=100)
pdf.set_font("Arial", size=12)
# pdf.ln(85)  # move 85 down
# pdf.cell(200, 10, txt="{}".format(image_path), ln=1)
pdf_path = '/tmp/MTG/' + tstamp + '.pdf'
pdf.output(pdf_path)