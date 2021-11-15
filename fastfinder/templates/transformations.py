# Transformations for: 
    # Johnson-Cousins UBVRI -> SDSS ugriz based off of Jordi et al. (2006): Empirical color transformations between SDSS photometry and other photometric systems
    # SDSS griz -> PS1 grizyw based off of J.L. Tonry et al. (2012): The Pan-STARRS1 Photometric System
    # PS1 gri -> ATLAS co based off of J. L. Tonry et al. (2018): ATLAS: A HIGH-CADENCE ALL-SKY SURVEY SYSTEM
    # Assuming SDSS ugriz ~= LSST ugriz ~= ZTF gr

import math as m

dist_mod = 33.17
dist_mod_err = 0.15
first_mjd = 58988.0

ebv_jc_U = ''
ebv_jc_B = ''
ebv_jc_V = ''
ebv_jc_R = ''
ebv_jc_I = ''
ebv_mass_J = ''
ebv_mass_H = ''
ebv_mass_K = ''

ebv_sdss_u = 0.059
ebv_sdss_g = 0.046
ebv_sdss_r = 0.032
ebv_sdss_i = 0.023
ebv_sdss_z = 0.017

ebv_ps_g = 0.044
ebv_ps_r = 0.031
ebv_ps_i = 0.023
ebv_ps_z = 0.018
ebv_ps_y = 0.015
ebv_ps_w = 0.032

ebv_atlas_c = round(0.49*ebv_ps_g + 0.51*ebv_ps_r,3)
ebv_atlas_o = round(0.55*ebv_ps_r + 0.45*ebv_ps_i,3)


current_mjd = 59021.235

jc_U = ''
jc_U_err = ''
jc_B = ''
jc_B_err = ''
jc_V = ''
jc_V_err = ''
jc_R = ''
jc_R_err = ''
jc_I = ''
jc_I_err = ''

sdss_u = ''
sdss_u_err = ''
sdss_g = 20.63
sdss_g_err = 0.12
sdss_r = 19.95
sdss_r_err = 0.07
sdss_i = ''
sdss_i_err = ''
sdss_z = ''
sdss_z_err = ''

ps_g = ''
ps_g_err = ''
ps_r = ''
ps_r_err = ''
ps_i = ''
ps_i_err = ''
ps_z = ''
ps_z_err = ''
ps_y = ''
ps_y_err = ''
ps_w = ''
ps_w_err = ''

atlas_c = ''
atlas_c_err = ''
atlas_o = ''
atlas_o_err = ''



if sdss_i == '' and jc_R != '' and jc_I != '':
    sdss_i = 0.329 + 0.247*(jc_R - jc_I) + jc_I
    sdss_i_err = m.sqrt(0.002**2 + ((0.003/0.247)**2 + (jc_R_err/jc_R)**2)**2 + ((0.003/0.247)**2 + (jc_I_err/jc_I)**2)**2 + jc_I_err**2)
    if sdss_i_err > 0.5:
        sdss_i = ''
        sdss_i_err = ''


if sdss_r == '' and jc_V != '' and jc_R != '':
    if jc_V - jc_R <= 0.93:
        sdss_r = 0.088 + 0.267*(jc_V - jc_R) + jc_R
        sdss_r_err = m.sqrt(0.003**2 + ((0.005/0.267)**2 + (jc_V_err/jc_V)**2)**2 + ((0.005/0.267)**2 + (jc_R_err/jc_R)**2)**2 + jc_R_err**2)
        if sdss_r_err > 0.5:
            sdss_r = ''
            sdss_r_err = ''
    if jc_V - jc_R > 0.93:
        sdss_r = -0.370 + 0.770*(jc_V - jc_R) + jc_R
        sdss_r_err = m.sqrt(0.040**2 + ((0.040/0.770)**2 + (jc_V_err/jc_V)**2)**2 + ((0.040/0.770)**2 + (jc_R_err/jc_R)**2)**2 + jc_R_err**2)
        if sdss_r_err > 0.5:
            sdss_r = ''
            sdss_r_err = ''
elif sdss_r == '' and sdss_i != '' and jc_R != '' and jc_I != '':
    sdss_r = -0.236 + 1.007*(jc_R - jc_I) + sdss_i
    sdss_r_err = m.sqrt(0.003**2 + ((0.005/1.007)**2 + (jc_R_err/jc_R)**2)**2 + ((0.005/1.007)**2 + (jc_I_err/jc_I)**2)**2 + sdss_i_err**2)
    if sdss_r_err > 0.5:
        sdss_r = ''
        sdss_r_err = ''


if sdss_g == '' and jc_B != '' and jc_V != '':
    sdss_g = -0.124 + 0.630*(jc_B - jc_V) + jc_V
    sdss_g_err = m.sqrt(0.002**2 + ((0.002/0.630)**2 + (jc_B_err/jc_B)**2)**2 + ((0.002/0.630)**2 + (jc_V_err/jc_V)**2)**2 + jc_V_err**2)
    if sdss_g_err > 0.5:
        sdss_g = ''
        sdss_g_err = ''
elif sdss_g == '' and sdss_r != '' and jc_V != '' and jc_R != '':
    sdss_g = -0.139 + 1.646*(jc_V - jc_R) + sdss_r
    sdss_g_err = m.sqrt(0.004**2 + ((0.008/1.646)**2 + (jc_V_err/jc_V)**2)**2 + ((0.008/1.646)**2 + (jc_R_err/jc_R)**2)**2 + sdss_r_err**2)
    if sdss_g_err > 0.5:
        sdss_g = ''
        sdss_g_err = ''
    

if sdss_u == '' and sdss_g != '' and jc_U != '' and jc_B != '' and jc_V != '':
    sdss_u = 0.720 + 0.750*(jc_U - jc_B) + 0.770*(jc_B - jc_V) + sdss_g
    sdss_u_err = m.sqrt(0.040**2 + ((0.050/1.750)**2 + (jc_U_err/jc_U)**2)**2 + ((0.050/1.750)**2 + (jc_B_err/jc_B)**2)**2 + ((0.070/1.770)**2 + (jc_B_err/jc_B)**2)**2 + ((0.070/1.770)**2 + (jc_V_err/jc_V)**2)**2 + sdss_g_err**2)
    if sdss_u_err > 0.5:
        sdss_u = ''
        sdss_u_err = ''


if sdss_z == '' and sdss_r != '' and jc_R != '' and jc_I != '':
    sdss_z = 0.386 - 1.584*(jc_R - jc_I) + sdss_r
    sdss_z_err = m.sqrt(0.005**2 + ((0.008/1.584)**2 + (jc_R_err/jc_R)**2)**2 + ((0.008/1.584)**2 + (jc_I_err/jc_I)**2)**2 + sdss_r_err**2)
    if sdss_z_err > 0.5:
        sdss_z = ''
        sdss_z_err = ''


if sdss_g != '' and sdss_r != '' and jc_B == '' and jc_V == '':
    ps_g = -0.012 - 0.139*(sdss_g - sdss_r) + sdss_g
    ps_g_err = m.sqrt((0.139*sdss_g_err)**2 + (0.139*sdss_r_err)**2 + sdss_g_err**2) + 0.007
    if ps_g_err > 0.5:
        ps_g = ''
        ps_g_err = ''
elif jc_B != '' and jc_V != '':
    ps_g = -0.104 - 0.523*(jc_B - jc_V) + jc_B
    ps_g_err = m.sqrt((0.523*jc_B_err)**2 + (0.523*jc_V_err)**2 + jc_B_err**2) + 0.013
    if ps_g_err > 0.5:
        ps_g = ''
        ps_g_err = ''


if sdss_g != '' and sdss_r != '' and jc_B == '' and jc_V == '':
    ps_r = 0.000 - 0.007*(sdss_g - sdss_r) + sdss_r
    ps_r_err = m.sqrt((0.007*sdss_g_err)**2 + (0.007*sdss_r_err)**2 + sdss_r_err**2) + 0.002
    if ps_r_err > 0.5:
        ps_r = ''
        ps_r_err = ''
elif jc_B != '' and jc_V != '':
    ps_r = 0.077 - 0.415*(jc_B - jc_V) + jc_V
    ps_r_err = m.sqrt((0.415*jc_B_err)**2 + (0.415*jc_V_err)**2 + jc_V_err**2) + 0.025
    if ps_r_err > 0.5:
        ps_r = ''
        ps_r_err = ''


if sdss_g != '' and sdss_r != '' and sdss_i != '' and jc_B == '' and jc_V == '' and jc_I == '':
    ps_i = 0.004 - 0.014*(sdss_g - sdss_r) + sdss_i
    ps_i_err = m.sqrt((0.014*sdss_g_err)**2 + (0.014*sdss_r_err)**2 + sdss_i_err**2) + 0.003
    if ps_i_err > 0.5:
        ps_i = ''
        ps_i_err = ''
elif jc_B != '' and jc_V != '' and jc_I != '':
    ps_i = 0.343 + 0.126*(jc_B - jc_V) + jc_I
    ps_i_err = m.sqrt((0.126*jc_B_err)**2 + (0.126*jc_V_err)**2 + jc_I_err**2) + 0.013
    if ps_i_err > 0.5:
        ps_i = ''
        ps_i_err = ''


if sdss_g != '' and sdss_r != '' and sdss_z != '':
    ps_z = -0.013 + 0.039*(sdss_g - sdss_r) + sdss_z
    ps_z_err = m.sqrt((0.039*sdss_g_err)**2 + (0.039*sdss_r_err)**2 + sdss_z_err**2) + 0.009
    if ps_z_err > 0.5:
        ps_z = ''
        ps_z_err = ''


if sdss_g != '' and sdss_r != '' and sdss_z != '':
    ps_y = 0.031 - 0.095*(sdss_g - sdss_r) + sdss_z
    ps_y_err = m.sqrt((0.095*sdss_g_err)**2 + (0.095*sdss_r_err)**2 + sdss_z_err**2) + 0.024
    if ps_y_err > 0.5:
        ps_y = ''
        ps_y_err = ''


if sdss_g != '' and sdss_r != '':
    ps_w = 0.012 + 0.039*(sdss_g - sdss_r) + sdss_r
    ps_w_err = m.sqrt((0.039*sdss_g_err)**2 + (0.039*sdss_r_err)**2 + sdss_r_err**2) + 0.025
    if ps_w_err > 0.5:
        ps_w = ''
        ps_w_err = ''
elif ps_g != '' and ps_r != '' and ps_i != '':
    ps_w = (ps_g + ps_r + ps_i) / 3.0
    ps_w_err = m.sqrt(ps_g_err**2 + ps_r_err**2 + ps_i_err**2) / 3.0
    if ps_w_err > 0.5:
        ps_w = ''
        ps_w_err = ''


if ps_g != '' and ps_r != '':
    atlas_c = 0.49*ps_g + 0.51*ps_r
    atlas_c_err = m.sqrt((0.49*ps_g_err)**2 + (0.51*ps_r_err)**2)
    if atlas_c_err > 0.5:
        atlas_c = ''
        atlas_c_err = ''


if ps_r != '' and ps_i!= '':
    atlas_o = 0.55*ps_r + 0.45*ps_i
    atlas_o_err = m.sqrt((0.55*ps_r_err)**2 + (0.45*ps_i_err)**2)
    if atlas_o_err > 0.5:
        atlas_o = ''
        atlas_o_err = ''


if first_mjd != '' and current_mjd != '':
    phase = round(current_mjd - first_mjd,1)
if sdss_u != '':
    sdss_u -= ebv_sdss_u
    sdss_u = round(sdss_u - dist_mod,3)
    sdss_u_err = round(m.sqrt((sdss_u_err**2) + (dist_mod_err**2)),3)
if sdss_g != '':
    sdss_g -= ebv_sdss_g
    sdss_g = round(sdss_g - dist_mod,3)
    sdss_g_err = round(m.sqrt((sdss_g_err**2) + (dist_mod_err**2)),3)
if sdss_r != '':
    sdss_r -= ebv_sdss_r
    sdss_r = round(sdss_r - dist_mod,3)
    sdss_r_err = round(m.sqrt((sdss_r_err**2) + (dist_mod_err**2)),3)
if sdss_i != '':
    sdss_i -= ebv_sdss_i
    sdss_i = round(sdss_i - dist_mod,3)
    sdss_i_err = round(m.sqrt((sdss_i_err**2) + (dist_mod_err**2)),3)
if sdss_z != '':
    sdss_z -= ebv_sdss_z
    sdss_z = round(sdss_z - dist_mod,3)
    sdss_z_err = round(m.sqrt((sdss_z_err**2) + (dist_mod_err**2)),3)
if ps_w != '':
    ps_w -= ebv_ps_w
    ps_w = round(ps_w - dist_mod,3)
    ps_w_err = round(m.sqrt((ps_w_err**2) + (dist_mod_err**2)),3)
if atlas_c != '':
    atlas_c -= ebv_atlas_c
    atlas_c = round(atlas_c - dist_mod,3)
    atlas_c_err = round(m.sqrt((atlas_c_err**2) + (dist_mod_err**2)),3)
if atlas_o != '':
    atlas_o -= ebv_atlas_o
    atlas_o = round(atlas_o - dist_mod,3)
    atlas_o_err = round(m.sqrt((atlas_o_err**2) + (dist_mod_err**2)),3)



mag_list = [
    str(sdss_u), str(sdss_g), str(sdss_r), str(sdss_i), str(sdss_z),
    str(ps_w),
    str(atlas_c), str(atlas_o)
    ]

mag_err_list = [
    str(sdss_u_err), str(sdss_g_err), str(sdss_r_err), str(sdss_i_err), str(sdss_z_err),
    str(ps_w_err),
    str(atlas_c_err), str(atlas_o_err)
    ]



print(' ')
print(
    str(phase)+','+
    mag_list[0]+','+mag_err_list[0]+','+mag_list[1]+','+mag_err_list[1]+','+mag_list[2]+','+mag_err_list[2]+','+mag_list[3]+','+mag_err_list[3]+','+mag_list[4]+','+mag_err_list[4]+','+
    mag_list[5]+','+mag_err_list[5]+','+
    mag_list[6]+','+mag_err_list[6]+','+mag_list[7]+','+mag_err_list[7]
    )
print(' ')