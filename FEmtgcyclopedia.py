 #!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the frontend, generating Pdf file with selected parameters

# TODO: still some glitches with sorting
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
import shutil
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

COMP_DIR = os.path.join(DATA_DIR, 'compilation')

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


\\title{%%%Title}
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
def make_latex_file(set_list, giventitle):
    tstamp = time.strftime('%Y%m%d%H%M%S')
    out_file_path = os.path.join(COMP_DIR, tstamp + '-catalog.tex')
    out_file = open(out_file_path, "a")
    book_title = "MTG Card Catalog"
    if giventitle:
        book_title = giventitle
    mod_latex_document_begin = latex_document_begin.replace('%%%Title', book_title)
    out_file.write(mod_latex_document_begin)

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
            mod_tex_set_middle = mod_tex_set_middle + 'Parent set code & {} \\\\ \n '.format(
                set_data[cset]['parent_set_code'])

        mod_tex_set_middle = mod_tex_set_middle + latex_section_begin_3.replace('%%%Set_logo', set_logo)
        mod_tex_set_middle = mod_tex_set_middle.replace('_', '\\_')

        out_file.write(mod_tex_set_middle)

        page_cards = []
        # pprint.pprint(card_data[cset])
        for c in card_data[cset]:
            pattern = '^\d+$'
            if re.match(pattern, c['collector_number']):
                c['collector_number'] = str(c['collector_number']).zfill(3)
            else:
                c['collector_number'] = str(c['collector_number']).zfill(5)

        for c in sorted(card_data[cset], key=lambda i: i['collector_number']):
            #   print("{} card {}, set {}".format(c['collector_number'], c['name'], cset))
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
    comp_cmd = "lualatex --shell-escape -interaction=nonstopmode {}".format(latex_file_path)
    os.chdir(COMP_DIR)
    os.system(comp_cmd)
    root, _ = os.path.splitext(latex_file_path)
    pdf_name = root.split('/')[-1] + '.pdf'
    pdf_path = os.path.join(COMP_DIR, pdf_name)
    final_pdf_path = os.path.join(DATA_DIR, pdf_name)
    if not os.path.exists(pdf_path):
        print("{} didn't generate {}".format(latex_file_path, pdf_path))
    else:
        # second compile for toc
        os.system(comp_cmd)
        print('Moving {} to {}'.format(pdf_path, final_pdf_path))
        shutil.move(pdf_path, final_pdf_path)


# Various tries
# blacklist = ['tjmp', 'plist', 'pdp11']
# set_list = ['mb1', 'fmb1', 'cmb1', 'v10', 'v11', 'v12', 'drb', 'olgc', 'shm', 'lrw', 'tsp', 'plist', 'bfz', 'lea',
#             'akh', 'm15', 'ori', 'mmq']
# set_list = ['opca', 'pvan', 'pmoa', 'oe01', 'tm15', 'und']
# set_list = ['emn']
# set_list = ['mb1', 'prm', 'psal', '10e', 'jmp', '5ed', 'eld', 'm21', 'iko', '2xm', 'ice', '4ed', '4bb', '8ed',
#             '9ed', 'thb', 'c13', 'usg', '7ed']

# every set that contain transform, dfc, artseries, df tokens
# set_list = ['amh1', 'dka', 'emn', 'f12', 'f17', 'f18', 'gs1', 'h17', 'isd', 'l16', 'l17', 'm19', 'ori', 'pdka',
#             'pemn', 'phel', 'pisd', 'pm19', 'pori', 'prix', 'prm', 'ps15', 'psoi', 'ptg', 'pxln', 'pxtc', 'rix',
#             'soi', 'ta25', 'tgk1', 'tust', 'v17', 'xln', 'znr']


# Final book list, with every set, split into ~5k ish cards
# books = [
#     ['lea', 'leb', '2ed', 'cei', 'ced', 'arn', 'atq', 'fbb', '3ed', 'leg', 'sum', 'pdrc', 'drk', 'phpr', 'fem', 'plgm',
#      'pmei', '4bb', '4ed', 'ice', 'chr', 'rin', 'ren', 'hml'],
#     ['ptc', 'all', 'rqs', 'parl', 'pcel', 'pred', 'mir', 'mgb', 'itp', 'vis', '5ed', 'pmic', 'past', 'ppod', 'pvan',
#      'por', 'wth', 'wc97', 'ppre', 'tmp', 'jgp', 'sth', 'exo', 'p02', 'tugl', 'ugl', 'wc98', 'palp', 'usg', 'ath',
#      'pal99', 'g99', 'ulg', '6ed', 'uds', 's99', 'ptk', 'pgru', 'pwor', 'wc99', 'pwos'],
#     ['mmq', 'brb', 'psus', 'pal00', 'fnm', 'g00', 'pelp', 'nem', 's00', 'pcy', 'wc00', 'btd', 'inv', 'pal01', 'g01',
#      'mpr', 'f01', 'pls', '7ed', 'apc', 'psdg', 'wc01', 'ody', 'dkm', 'pal02', 'pr2', 'f02', 'g02', 'tor', 'jud', 'prm',
#      'phj', 'wc02', 'ons', 'pmoa', 'pjjt', 'pal03', 'f03', 'ovnt', 'g03', 'p03', 'lgn', 'scg', 'prel'],
#     ['8ed', 'wc03', 'mrd', 'pal04', 'p04', 'f04', 'g04', 'dst', '5dn', 'wc04', 'chk', 'unh', 'pmps', 'pal05', 'pjse',
#      'g05', 'p05', 'f05', 'bok', 'sok', '9ed', 'psal', 'rav', 'p2hg', 'pal06', 'pmps06', 'pjas', 'g06', 'phuk', 'p06',
#      'pgtw', 'f06', 'gpt', 'pcmp', 'dis', 'tcsp', 'csp', 'cst', 'tsp', 'tsb', 'hho', 'pres', 'pg07', 'pmps07', 'p07',
#      'f07', 'g07', 'plc', 'ppro', 'pgpx'],
#     ['fut', '10e', 'p10e', 't10e', 'psum', 'me1', 'tlrw', 'lrw', 'dd1', 'tdd1', 'pmps08', 'pg08', 'f08', 'g08', 'p08',
#      'mor', 'tmor', 'plpa', 'p15a', 'shm', 'tshm', 'teve', 'eve', 'drb', 'me2', 'pwpn', 'ala', 'tala', 'tdd2', 'dd2',
#      'pwp09', 'pdtp', 'pmps09', 'g09', 'f09', 'p09', 'pbok', 'con', 'tcon', 'purl', 'ddc', 'tddc', 'arb', 'tarb',
#      'pm10', 'm10', 'tm10', 'v09', 'ohop', 'hop', 'phop', 'me3', 'pzen', 'zen', 'tzen', 'ddd', 'tddd', 'h09', 'pdp10',
#      'pwp10', 'pmps10', 'g10', 'p10', 'f10', 'pwwk', 'twwk', 'wwk', 'dde', 'tdde', 'proe', 'troe', 'roe', 'dpa', 'oarc',
#      'arc', 'parc', 'pm11'],
#     ['m11', 'tm11', 'v10', 'ddf', 'tddf', 'psom', 'som', 'tsom', 'td0', 'pd2', 'pmps11', 'pdp12', 'pwp11', 'p11', 'g11',
#      'ps11', 'olgc', 'f11', 'me4', 'pmbs', 'tmbs', 'mbs', 'ddg', 'tddg', 'pnph', 'nph', 'tnph', 'td2', 'ocmd', 'pcmd',
#      'cmd', 'pm12', 'm12', 'tm12', 'v11', 'tddh', 'ddh', 'pisd', 'tisd', 'isd', 'pd3', 'pidw', 'pwp12', 'pdp13', 'l12',
#      'j12', 'f12', 'pdka', 'tdka', 'dka', 'tddi', 'ddi', 'phel', 'pavr', 'avr', 'tavr', 'opc2', 'pc2', 'pm13', 'tm13',
#      'm13', 'v12', 'ddj', 'tddj', 'rtr', 'prtr', 'trtr', 'ocm1', 'cm1', 'pdp14', 'pi13', 'l13', 'j13', 'f13', 'pgtc',
#      'gtc', 'tgtc', 'ddk', 'tddk', 'pwcq', 'pdgm', 'dgm', 'tdgm', 'mma', 'tmma'],
#     ['pm14', 'psdc', 'tm14', 'm14', 'v13', 'ddl', 'tddl', 'pths', 'thp1', 'ths', 'tths', 'tfth', 'oc13', 'c13', 'pdp15',
#      'pi14', 'l14', 'f14', 'j14', 'pbng', 'thp2', 'bng', 'tbng', 'tbth', 'tddm', 'ddm', 'pjou', 'jou', 'tjou', 'thp3',
#      'tdag', 'tmd1', 'md1', 'cns', 'tcns', 'vma', 'ps14', 'ppc1', 'pm15', 'tm15', 'm15', 'cp1', 'v14', 'ddn', 'tktk',
#      'ktk', 'pktk', 'oc14', 'c14', 'tc14', 'tjvc', 'tdvd', 'tgvl', 'dvd', 'tevg', 'evg', 'jvc', 'gvl', 'l15', 'j15',
#      'f15', 'ugin', 'cp2', 'frf', 'tfrf', 'pfrf', 'ddo', 'dtk', 'tdtk', 'pdtk', 'ptkdf', 'tpr', 'mm2', 'tmm2', 'ps15',
#      'cp3', 'pori'],
#     ['ori', 'tori', 'v15', 'ddp', 'tbfz', 'bfz', 'pss1', 'exp', 'pbfz', 'tc15', 'oc15', 'c15', 'pz1', 'l16', 'f16',
#      'j16', 'togw', 'ogw', 'pogw', 'ddq', 'tsoi', 'soi', 'w16', 'psoi', 'ema', 'tema', 'pemn', 'temn', 'emn', 'v16',
#      'cn2', 'tcn2', 'ddr', 'pkld', 'kld', 'tkld', 'mps', 'ps16', 'oc16', 'tc16', 'c16', 'pz2', 'tpca', 'pca', 'l17',
#      'f17', 'j17', 'taer', 'aer', 'paer', 'tmm3', 'mm3', 'tdds', 'dds', 'w17', 'pakh'],
#     ['akh', 'takh', 'mp2', 'tcma', 'cma', 'oe01', 'e01', 'phou', 'hou', 'thou', 'ps17', 'oc17', 'tc17', 'c17', 'te01',
#      'h17', 'htr', 'pxln', 'xln', 'txln', 'pss2', 'g17', 'ddt', 'tddt', 'pust', 'tust', 'ima', 'pxtc', 'v17', 'e02',
#      'tima', 'ust', 'f18', 'j18', 'trix', 'prix', 'rix', 'pnat', 'plny', 'a25', 'ta25', 'tddu', 'ddu', 'pdom', 'tdom',
#      'dom', 'cm2', 'tcm2', 'bbd', 'tbbd', 'pbbd', 'ss1', 'gs1', 'pm19', 'm19', 'tm19', 'pss3', 'xana', 'ana', 'pana',
#      'ps18', 'htr17', 'oc18'],
#     ['c18', 'tc18', 'tgrn', 'pgrn', 'grn', 'med', 'tmed', 'gk1', 'tgk1', 'prwk', 'g18', 'gnt', 'puma', 'uma', 'tuma',
#      'opca', 'pf19', 'prna', 'trna', 'rna', 'gk2', 'tgk2', 'prw2', 'j19', 'twar', 'war', 'pwar', 'tmh1', 'amh1', 'pmh1',
#      'mh1', 'ss2', 'ppp1', 'pm20', 'tm20', 'm20', 'ps19', 'tc19', 'htr18', 'c19', 'oc19', 'teld', 'peld', 'eld', 'ptg',
#      'cmb1'],
#     ['mb1', 'tgn2', 'gn2', 'ha1', 'psld', 'sld', 'pf20', 'j20', 'pthb', 'tthb', 'thb', 'tund', 'und', 'fmb1', 'ha2',
#      'oc20', 'tc20', 'c20', 'piko', 'iko', 'tiko', 'plgs', 'ha3', 'slu', 'tm21', 'fjmp', 'ss3', 'pm21', 'm21', 'ajmp',
#      'jmp', '2xm', 't2xm', 'anb', 'akr', 'pznr', 'tznr', 'sznr', 'mznr', 'aznr', 'znr', 'znc', 'zne', 'plist', 'cmr',
#      'cc1', 'tsr'],
# ]



books = [
    ['lea', 'ren', 'hml'],
    ['ptc', 'all', 'wc99', 'pwos'],
    ['mmq',  'ppro', 'pgpx'],
    ['fut', 'parc', 'pm11'],
    ['m11', 'tmma'],
    ['pm14', 'psdc', 'pori'],
    ['ori',  'w17', 'pakh'],
    ['akh', 'htr17', 'oc18'],
    ['c18', 'tc18', 'cmb1'],
    ['cmr', 'cc1', 'tsr'],
]

for index, set_list in enumerate(books):
    title = "MTG Card Catalog vol {}/{}, {} to {}".format(index + 1, len(books), set_list[0], set_list[-1])
    fp = make_latex_file(set_list, title)
    compile_latex_file(fp)
