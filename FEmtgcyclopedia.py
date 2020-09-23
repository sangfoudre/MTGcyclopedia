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

tex_header = '''
\\documentclass[a4paper,12pt,twoside]{article}
\\usepackage{graphicx}
\\usepackage{tabularx}
\\usepackage[a4paper, left=1cm, right=1cm, top=17mm, bottom=20mm, total={19cm, 26cm}]{geometry}
\\usepackage{fontspec}
\\usepackage{fancyhdr}
\\usepackage[colorlinks=true,linkcolor=blue]{hyperref}

\\renewcommand*\\contentsname{Set list}

\\begin{document}

\\setmainfont[Path=/EXT/BIG/MTG/fonts]{Beleren2016-Bold.ttf}

\\pagestyle{fancy}
\\fancyhf{}
\\fancyhead[LE,RO]{MTG Card Catalog}
% fancy head has an icon per section
\\fancyfoot[LE,RO]{\\leftmark}
\\fancyfoot[RE,LO]{Page \\thepage}


\\title{MTG Card Catalog}
\\author{Proudly presented by \\href{mailto:sangfoudre@gmail.com}{sangfoudre@gmail.com} with the help of \\LaTeX, Python and \\href{https://scryfall.com}{Scryfall}}
\\maketitle
\\newpage

\\tableofcontents
\\pagebreak

'''

print(tex_header)
