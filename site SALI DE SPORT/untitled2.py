# -*- coding: utf-8 -*-
"""
Created on Wed May 13 08:28:19 2026

@author: Acer
"""

import os
if os.path.exists('gym_reviews.db'):
    os.remove('gym_reviews.db')
    print("✅ Baza de date veche a fost ștearsă")