#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the frontend, generating Pdf file with selected parameters


# TODO: compress file
# TODO: scryfall link on images
# TODO: embed fonts, compress PDF
# TODO: find a way to note current card number on page / header / footer ?
# TODO: should have another layout for planes ?

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################

import json
import operator
import os
import pprint
import re
import time

########################################################################################################################
#
# CONSTANTS
#
########################################################################################################################

STATIC_DIR = '/EXT/staticMTG'
PH_image_path = os.path.join(STATIC_DIR, 'PHalpha.png')
BG_image_path = os.path.join(STATIC_DIR, 'bg.jpg')

DATA_DIR = '/EXT/MTG'

########################################################################################################################
#
# LATEX PARTS
#
########################################################################################################################

latex_document_begin = '''\\documentclass[a4paper,12pt,twoside]{article}
\\usepackage{graphicx}
\\usepackage{tabularx}
\\usepackage[a4paper, left=1cm, right=1cm, top=17mm, bottom=20mm, total={19cm, 26cm}]{geometry}
\\usepackage{fontspec}
\\usepackage{fancyhdr}
\\usepackage[colorlinks=true,linkcolor=blue]{hyperref}
\\usepackage{svg}
\\renewcommand*\\contentsname{Set list}
\\usepackage[pages=all]{background}

\\backgroundsetup{
scale=1,
color=black,
opacity=0.4,
angle=0,
contents={%
  \includegraphics[width=\paperwidth,height=\paperheight]{ /EXT/staticMTG/bg.jpg}
  }%
}
\\begin{document}

\\fontspec [ Path = /EXT/staticMTG/fonts/ ]{Beleren2016-Bold.ttf}
\\setmainfont{Beleren2016-Bold.ttf}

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
\\tableofcontents{}
\\newpage
'''

latex_document_end = '''
\\end{document}
'''

latex_section_begin_1 = '''

\\section{%%%Set_string}
\\fancyhead[RE,LO]{\includesvg[height=7mm]{%%%Set_logo}}
\\graphicspath{{%%%Set_imgpath}}

'''

latex_section_begin_2 = '''
\\begin{tabular}{ ll }
Set name & %%%Set_name \\\\
Set code & %%%Set_code \\\\
Release date & %%%Release_date \\\\
Number of cards & %%%Card_count \\\\
Set type & %%%Set_type %%%digital \\\\
'''

latex_section_begin_3 = '''
\\end{tabular}
\\begin{center}
\\includesvg[width=10cm]{%%%Set_logo}
\\pagebreak
'''

latex_section_end = '''

\\end{center}
\\pagebreak
'''

latex_tab_begin = '''

\\begin{tabularx}{\\textwidth}{ XXX }
'''

# latex_row_item = '\\href{%%%L}{\\includegraphics[width=58mm]{%%%0}}'
latex_row_item = '\\includegraphics[width=58mm]{%%%0}'

latex_tab_end = '''
\\end{tabularx}
'''

latex_page_end = '''

\\end{tabularx}
\\newpage
'''


########################################################################################################################
#
# FUNCTIONS
#
########################################################################################################################


# Load card data in memory
def load_data(set_list):
    if not isinstance(set_list, list):
        print("load_data did not receive a correct set list")
    card_file = os.path.join(DATA_DIR, 'metadata', 'all_cards_by_sets.json')
    all_cards_data = json.loads(open(card_file, "r").read())

    subset_data = {}
    for cset in sorted(set_list):
        subset_data[cset] = sorted(all_cards_data[cset], key=lambda k: k['collector_number'])

    # pprint.pprint(subset_data)
    # tstamp = time.strftime('%Y%m%d%H%M%S')

    # tmp_file_path = os.path.join(DATA_DIR, tstamp + '-test.json')
    # with open(tmp_file_path, "w") as tmp_file:
    #     json.dump(subset_data, tmp_file)

    return subset_data


# load set data in memory
def load_sets(set_list):
    if not isinstance(set_list, list):
        print("load_data did not receive a correct set list")
    sets_file = os.path.join(DATA_DIR, 'metadata', 'all_sets.json')
    all_sets_data = json.loads(open(sets_file, "r").read())
    subset_data = {}
    for cset in sorted(set_list):
        # subset_data[cset] = sorted(all_sets_data[cset], key=lambda k: k['code'])
        subset_data[cset] = all_sets_data[cset]
    return subset_data


# let's try mono file first
def make_latex_file():
    tstamp = time.strftime('%Y%m%d%H%M%S')
    out_file_path = os.path.join(DATA_DIR, tstamp + '-catalog.tex')
    out_file = open(out_file_path, "a")
    out_file.write(latex_document_begin)

    # Various tries
    # set_list = ['mb1', 'fmb1', 'cmb1', 'v10', 'v11', 'v12', 'drb', 'olgc', 'shm', 'lrw', 'tsp', 'plist', 'bfz', 'lea', 'akh', 'm15', 'ori', 'mmq']
    # set_list = ['opca', 'pvan', 'pmoa', 'oe01', 'tm15', 'und']
    # set_list = ['emn']
    # set_list = ['mb1', 'prm', 'psal', '10e', 'jmp', '5ed', 'eld', 'm21', 'iko', '2xm', 'ice', '4ed', '4bb', '8ed', '9ed', 'thb', 'c13', 'usg', '7ed']

    # every set that contain transform, dfc, artseries, df tokens
    set_list = ['amh1', 'dka', 'emn', 'f12', 'f17', 'f18', 'gs1', 'h17', 'isd', 'l16', 'l17', 'm19', 'ori', 'pdka', 'pemn', 'phel', 'pisd', 'pm19', 'pori', 'prix', 'prm', 'ps15', 'psoi', 'ptg', 'pxln', 'pxtc', 'rix', 'soi', 'ta25', 'tgk1', 'tust', 'v17', 'xln', 'znr']

    set_data = load_sets(set_list)
    card_data = load_data(set_list)

    set_date_assoc = {}
    for cs in set_list:
        set_date_assoc[cs] = set_data[cs]['released_at']

    set_date_assoc = dict(sorted(set_date_assoc.items(), key=operator.itemgetter(1)))

    pprint.pprint(set_date_assoc)

    for cset in set_date_assoc:
        set_str = set_data[cset]['code'].upper() + ": " + set_data[cset]['name']
        set_logo = set_data[cset]['icon_fullpath'].replace('.svg', '')
        set_imgpath = os.path.join(DATA_DIR, 'sets', cset)

        mod_tex_set_begin = latex_section_begin_1.replace('%%%Set_string', set_str)
        mod_tex_set_begin = mod_tex_set_begin.replace('%%%Set_logo', set_logo)
        mod_tex_set_begin = mod_tex_set_begin.replace('%%%Set_imgpath', set_imgpath)

        # modified version of latex_section_begin
        out_file.write(mod_tex_set_begin)

        mod_tex_set_middle = latex_section_begin_2.replace('%%%Set_name', set_data[cset]['name'])
        mod_tex_set_middle = mod_tex_set_middle.replace('%%%Set_code', set_data[cset]['code'])
        mod_tex_set_middle = mod_tex_set_middle.replace('%%%Release_date', set_data[cset]['released_at'])
        mod_tex_set_middle = mod_tex_set_middle.replace('%%%Card_count', str(set_data[cset]['card_count']))
        mod_tex_set_middle = mod_tex_set_middle.replace('%%%Set_type', set_data[cset]['set_type'])
        if set_data[cset]['digital']:
            mod_tex_set_middle = mod_tex_set_middle.replace('%%%digital', ' (Digital only)')
        else:
            mod_tex_set_middle = mod_tex_set_middle.replace('%%%digital', '')

        if 'block' in set_data[cset].keys() and set_data[cset]['block'] != "":
            mod_tex_set_middle = mod_tex_set_middle + 'Block & {} \\\\ \n '.format(set_data[cset]['block'])
        if 'block_code' in set_data[cset].keys() and set_data[cset]['block_code'] != "":
            mod_tex_set_middle = mod_tex_set_middle + 'Block code & {} \\\\ \n '.format(set_data[cset]['block_code'])
        if 'parent_set_code' in set_data[cset].keys() and set_data[cset]['parent_set_code'] != "":
            mod_tex_set_middle = mod_tex_set_middle + 'Parent set code & {} \\\\ \n '.format(set_data[cset]['parent_set_code'])

        mod_tex_set_middle = mod_tex_set_middle + latex_section_begin_3.replace('%%%Set_logo', set_logo)
        mod_tex_set_middle = mod_tex_set_middle.replace('_', '\\_')

        out_file.write(mod_tex_set_middle)

        page_cards = []
        # pprint.pprint(card_data[cset])
        for c in card_data[cset]:
            pattern = '^\d+$'
            if re.match(pattern, c['collector_number']):
                c['collector_number'] = str(c['collector_number']).zfill(3)

        for c in sorted(card_data[cset], key=lambda i: i['collector_number']):
            if 'image_file_path' not in c.keys():
                print('{} does not have associated image'.format(c['name']))
                continue
            c_path = (c['image_file_path'])  # .replace('/EXT/MTG', '/EXT/MTG/sets')
            # c_path = (c['image_file_path']).replace('/EXT/MTG', '/tmp/conv')
            c_path = c_path.replace('.png', '.jpg')
            page_cards.append(c_path)

        # padding the list with blank card like image until card count is a multiple of 9

        pad_count = 0
        if len(page_cards) % 9 != 0:
            for i in range(1, 10 - len(page_cards) % 9):
                page_cards.append(PH_image_path)
                pad_count = pad_count + 1

        row_count = 0
        while len(page_cards):
            if row_count % 3 == 0:
                out_file.write(latex_tab_begin)
            row = latex_row_item.replace('%%%0', str(page_cards.pop(0)))
            row = row + ' & '
            row = row + latex_row_item.replace('%%%0', str(page_cards.pop(0)))
            row = row + ' & '
            row = row + latex_row_item.replace('%%%0', str(page_cards.pop(0)))
            row = row + ' \\\\ \n'
            out_file.write(row)
            row_count = row_count + 1

            if row_count % 3 == 0:
                out_file.write(latex_page_end)

        out_file.write(latex_section_end)

    out_file.write(latex_document_end)
    out_file.close()
    return out_file_path


def compile_latex_file(latex_file_path):
    pass


fp = make_latex_file()
print("Latex file written to {}".format(fp))
