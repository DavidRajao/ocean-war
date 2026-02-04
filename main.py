# -*- coding: utf-8 -*-
"""
Projet : Ocean War Sujet 2
Auteur : RAJAONARIVELO David
Date de création : 19/03/2025
Description : 
"""

#Modules importés
from tkinter import *
import random
import math
import numpy as np
import re
from AlgoLee_v02 import calculLaby
from datetime import datetime, timedelta
from os import path

# ----------------------------------------------------------------
# Variables globales
# ----------------------------------------------------------------

#Liste des entites mobiles (ID)
entitesMobiles=[]
#Liste des entités mobiles
typesEntiteMobile=[]
TYPE_ORGA_MARITIME=1
TYPE_ORGA_PETROL=5
TYPE_NAPPE_HYDRO=6

#A intégrer
etats_chargement=[]
ETAT_CHARGEMENT_MIN=0
ETAT_CHARGEMENT_MAX=100
#DEGAT_ORGA_PETROL=10

#Coordonnées initiales de tous les navires
coord_iEntitesMobiles_Init=[]#Abscisse Navires
coord_jEntitesMobiles_Init=[]#Ordonnée Navires

#Coordonnées actuelles de tous les navires
coord_iEntitesMobiles=[]#Abscisse Navires >> nombre réél à convertir en entier pour utiliser en coordonnées matricielle
coord_jEntitesMobiles=[]#Ordonnée Navires

#Vitesses actuelles de tous les navires
vitX=[]
vitY=[]
#Distance incrémentée à chaque déplacement
VIT_MAX_OrgaMaritime = 0.3
VIT_MAX_OrgaPetrole = 0.3

### Legende des Matrices de décor ###
#Zones naviguables
ZN=10#Zone maritime neutre : non explitée/non protégée
ZP=11#Zone maritime protégée
BP=20#Base portuaire pétrolière
PP=30#Plateforme pétrolière
BM=40#Base portuaire OMI
TR1=2#1er Triangle des bermudes
TR2=3#2eme Triangle des bermudes

#Zones non naviguable
ZT=50#Zone terrestre

#Matrice de la carte du Niveau 1
matValCarteN1 = [
    [ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT],
    [ZT, TR1, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, PP, ZN, ZN, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZP, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZT, ZN, BP, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZT, ZT, ZN, ZT, ZT, ZT, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZT, ZT, ZN, ZN, ZT, ZT, ZT, ZT, ZN, ZN, ZT, ZT, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZN, ZT, ZT, ZT, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZN, ZT, ZT, ZT, ZN, ZT],
    [ZT, ZN, BM, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZN, ZN, ZT, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZT, ZT, ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZT],
    [ZT, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, ZN, TR2, ZT],
    [ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT, ZT]
    ]
matValCarteN1_initial=np.copy(matValCarteN1)#Copie pout conservation des valeurs initiales durant la simulation

#Dimension de chaque case en pixel
LARG_CASE=40#Largeur
HAUT_CASE=40#Hauteur

#Dimensions
LARG_CANVAS = len(matValCarteN1)*LARG_CASE
HAUT_CANVAS = len(matValCarteN1[0])*HAUT_CASE

#Etat des animations et déplacements
etat_actif_depl_anim = False

#Demande d'arrêt
dde_arret = False

#Gestion du budget
budgetOM=budgetOM_INIT=1400
budgetOP=budgetOP_INIT=1800
tarifSANCTION=500#Tarif d'une sanction en cas de décrouverte d'une nappe
tarifVENTE=400#Tarif d'une vente de pétrole
tarifTRAITEMENT=300#Tarif de traitement de déchets
tarifDEGAT=700#Tarif de destruction d'une zone protégée

#durée de simulation
dureeSimulation=0#en s
tpsRafraichissement=0.1#en s
dureePP_Initiale=15#en s
dureePP=15#en s
dureeZP_Initiale=15#en s
dureeZP=15#en s
dureeTR_Initiale=12#duree d'appartion des triangles des bermudes (en s)
dureeTR=12#en s

#taille matrice
longueur=len(matValCarteN1[0])
largeur=len(matValCarteN1)

# ----------------------------------------------------------------
# Fonctions
# ----------------------------------------------------------------

"""
Obj: Tirage aléatoire d'un emplacement d'un type parmi ceux la liste passé en argument
Les zones en bordure ne sont pas prises en compte
Arg : liste des types zones qui nous interessent
Retour : liste de 2 élements : Coordonnées (en matriciel et non en pixel)

"""
def getCoordAleatoire(pTypesZones,pVoisinsEgalement=False,pBordure=0):

    dispo=False
    while (not dispo):
        i=random.randint(pBordure,len(matValCarteN1)-1-pBordure)
        j=random.randint(pBordure,len(matValCarteN1[0])-1-pBordure)
  
        if (pVoisinsEgalement):
            if(len(voisinsDisponibles(matValCarteN1,pTypesZones,j,i))==8):
                dispo=(matValCarteN1[j][i] in pTypesZones)
        else:
            dispo=(matValCarteN1[j][i] in pTypesZones)

    return [i,j]

"""
Obj : Recherche les coordonnées d'une zone unique et forcement présente
Arg : type de zone unique recherchée
Retour : Coordonnées trouvées
"""
def getCelluleZoneUnique(pTYPE_ZONE):
    dispo=False
    i=0
    j=0
    while (not dispo):
        if (matValCarteN1[j][i]==pTYPE_ZONE):
            dispo=True
        else:
            j+=1
            if j>=(len(matValCarteN1)):
                j=0
                i+=1
                if i>=(len(matValCarteN1[0])):
                    dispo=True#Rien n'a été trouvé             

    return [i,j]

"""
Obj: Convertion des coordonnées réélles en coordonnées entières pour consulter la matrice
Permet ainsi de connaître le type d'item qui occupe la case occupé par le navire
Retour : liste de 2 élements : Coordonnées (en matriciel et non en pixel)

"""
def getCelluleEntiteMobile(pNoEntiteMobile):
    return [round(coord_iEntitesMobiles[pNoEntiteMobile]),round(coord_jEntitesMobiles[pNoEntiteMobile])]

"""
Obj: Convertir les indices de tableau en coordonnées pixel 
Paramètres : indices du tableau niveau
Retour : liste des 2 coordonnées en pixel 
"""
def getConvertCoordNiveauEnCoordPixels(i,j):
    x=LARG_CASE*i
    y=HAUT_CASE*j
    return [x,y]

"""
Obj: Convertir les coordonnées pixel en indices de tableau niveau
Paramètres : coordonnées pixel
Retour : liste des 2 indices du tableau matValCarteN1
"""
def getConvertCoordPixelsEnCoordNiveau(x,y):
    i=int(x/(LARG_CASE-(x%LARG_CASE)))
    j=int(y/(HAUT_CASE-(y%HAUT_CASE)))
    return [i,j]

"""
Obj: Convertir les coordonnées pixel en indices de tableau niveau
Paramètres : image et nouvelles coordonnées en pixel
"""
def deplacerImage(im,newX,newY):
    global gestionCanvas
    gestionCanvas.coords(im,newX,newY,
                         newX+LARG_CASE,newY+HAUT_CASE)


"""
Obj: Gestion des évènements du clavier

"""
def evenements(event):
    global etat_actif_depl_anim

    if event.keysym=="Up":
        pilotage(0,0,-VIT_MAX_OrgaMaritime)# demarrage(0,-VIT_MAX_OrgaMaritime)#,btnHaut)
    elif event.keysym=="Down":
        pilotage(0,0,VIT_MAX_OrgaMaritime)#,btnBas)
    elif event.keysym=="Left":
        pilotage(0,-VIT_MAX_OrgaMaritime,0)#,btnGauche)
    elif event.keysym=="Right":
        pilotage(0,VIT_MAX_OrgaMaritime,0)#,btnDroite)
    
    #commandes en dessous ne fonctionnent que si le jeu est en cours
    if etat_actif_depl_anim :
        if event.keysym=="Escape":
            arret()
        elif event.keysym=="space":
            reprendre()     
        #Cheats codes
        elif event.keysym=="N" or event.keysym=="n" :
            disparaitreNappe()
        elif event.keysym=="V" or event.keysym=="v" :
            nouvelleZP()
        elif event.keysym=="P" or event.keysym=="p" :
            deplacerPP()
        
"""
Obj: faire disparaitre une nappe au hasard
"""        
def disparaitreNappe() :
    global budgetOP, budgetOM, vitX, vitY, etats_chargement
    
    a=random.randint(0,len(entitesMobiles)-1)
    i=1 
    while (typesEntiteMobile[a] != TYPE_NAPPE_HYDRO or etats_chargement[a] != ETAT_CHARGEMENT_MAX) and (i<len(entitesMobiles)*10) :
        a=random.randint(0,len(entitesMobiles)-1) #a est l'inidice d'une nappe hydro
        i+=1 #eviter que la boucle dure trop longtemps
    if i < len(entitesMobiles) :
        #Disparition de la nappe hydrocarbure
        etats_chargement[a]=ETAT_CHARGEMENT_MIN
        vitX[a]=0
        vitY[a]=0
        gestionCanvas.tag_lower(entitesMobiles[a])
        #diminution budget OP
        budgetOP=int(budgetOP)-tarifSANCTION
        lblBudgetOP.config(text = "Budget OP : "+str(budgetOP))
        #incrémentation du budget OM        
        budgetOM=int(budgetOM)+tarifTRAITEMENT
        lblBudgetOM.config(text = "Budget OM : "+str(budgetOM))
    
"""
Obj : fais apparaitre une nouvelle zone protégée sur la carte
"""
def nouvelleZP () :
    global dureeZP
    
    dureeZP=dureeZP_Initiale
    #déplacer la ZP
    newCoordZP=getCoordAleatoire([ZN],True,1)
    matValCarteN1[newCoordZP[1]][newCoordZP[0]]=ZP
    gestionCanvas.itemconfig(matImgCarteN1[newCoordZP[1]][newCoordZP[0]],image = imgZP)
    
"""
Obj : Déplace immédiatement la plateforme pétrolière
"""    
def deplacerPP() :
    global dureePP, matValCarteN1
    
    dureePP=dureePP_Initiale
    #déplacer la PP
    oldCoordPP=getCelluleZoneUnique(PP)
    newCoordPP=getCoordAleatoire([ZN],True,1)
    matValCarteN1[newCoordPP[1]][newCoordPP[0]]=PP
    matValCarteN1[oldCoordPP[1]][oldCoordPP[0]]=ZN
    gestionCanvas.itemconfig(matImgCarteN1[oldCoordPP[1]][oldCoordPP[0]],image = imgZN)
    gestionCanvas.itemconfig(matImgCarteN1[newCoordPP[1]][newCoordPP[0]],image = imgPP)

"""
Obj: Instanciation d'une nouvelle entité mobile (ex : navire, nappe hydrocarbure,etc..)
Param : Type d'entité mobile
"""
def creationEntiteMobile(pTypeEntiteMobile):
    global vitX,vitY,coord_iEntitesMobiles_Init,coord_jEntitesMobiles_Init,entitesMobiles
    global typesEntiteMobile,etats_chargement,gestionCanvas
    
    if (pTypeEntiteMobile==TYPE_ORGA_MARITIME):
        posInitEntiteMobile=getCelluleZoneUnique(BM)#voisinsDisponibles(matValCarteN1,[ZT],getCelluleZoneUnique(BM)[0],getCelluleZoneUnique(BM)[1])[0]
    elif (pTypeEntiteMobile==TYPE_ORGA_PETROL):
        posInitEntiteMobile=getCelluleZoneUnique(BP)
    elif (pTypeEntiteMobile==TYPE_NAPPE_HYDRO):
        posInitEntiteMobile=getCelluleZoneUnique(PP)
    coord_i_EntiteMobile=posInitEntiteMobile[0]
    coord_j_EntiteMobile=posInitEntiteMobile[1]

    coord_iEntitesMobiles_Init.append(coord_i_EntiteMobile)
    coord_jEntitesMobiles_Init.append(coord_j_EntiteMobile)
    coord_iEntitesMobiles.append(coord_i_EntiteMobile)
    coord_jEntitesMobiles.append(coord_j_EntiteMobile)

    vitX.append(0)
    vitY.append(0)
    
    coordPixel=getConvertCoordNiveauEnCoordPixels(posInitEntiteMobile[0],posInitEntiteMobile[1])
    
    #matValCarteN1[coord_j_EntiteMobile][coord_i_EntiteMobile]=pTypeEntiteMobile
    if (pTypeEntiteMobile==TYPE_ORGA_MARITIME):
        entitesMobiles.append(gestionCanvas.create_image(coordPixel[0],coordPixel[1], image=imgBateauOMempty,anchor=NW))
        etats_chargement.append(ETAT_CHARGEMENT_MIN)
        gestionCanvas.tag_raise(entitesMobiles[-1])
    elif (pTypeEntiteMobile==TYPE_ORGA_PETROL):
        entitesMobiles.append(gestionCanvas.create_image(coordPixel[0],coordPixel[1], image=imgBateauOPempty,anchor=NW))
        etats_chargement.append(ETAT_CHARGEMENT_MIN)
        gestionCanvas.tag_raise(entitesMobiles[-1])
    elif (pTypeEntiteMobile==TYPE_NAPPE_HYDRO):
        entitesMobiles.append(gestionCanvas.create_image(coordPixel[0],coordPixel[1], image=imgZH,anchor=NW))
        etats_chargement.append(ETAT_CHARGEMENT_MAX)
    
    typesEntiteMobile.append(pTypeEntiteMobile)

"""
Obj: Démarrage des déplacements des entités mobiles
Param :
    pVitesseX : Vitesse demandée par le joueur sur l'axe des abcisses
    pVitesseY : Vitesse demandée par le joueur sur l'axe des ordonnées
    pBtn : Bouton utilisé dont l'apparence doit mise à jour
"""
def pilotage(pNoEntiteMobile,pVitesseX,pVitesseY):
    global dde_arret,etat_actif_depl_anim,vitX,vitY
    
    if etat_actif_depl_anim == True:
        vitX[pNoEntiteMobile]=pVitesseX
        vitY[pNoEntiteMobile]=pVitesseY

"""
Obj: Appel récursif des déplacements de toutes les entités mobiles
Basculer la valeur de dde_arret à True pour stopper les déplacements
"""
def gestion_deplacements():

    global etat_actif_depl_anim, dde_arret,dureeSimulation
    global dureePP,dureeZP, dureeTR, imgCarteLigne,gestionCanvas
    
    for noEntiteMobile in range(len(entitesMobiles)):
        deplacement(noEntiteMobile)#,typesEntiteMobile[i])

    #Gestion des évolutions des zones PP et ZP
    dureePP-=tpsRafraichissement
    dureeZP-=tpsRafraichissement
    dureeTR-=tpsRafraichissement
    if (dureePP<0):#la PP a terminé son exploitation, une nouvelle doit être construite
        deplacerPP()
    if (dureeZP<0):#la ZP est suffisemment développée et une nouvelle peut être aménagée
        nouvelleZP()
    
    if (dureeTR<0) : #fin de la durée des triangles des bermudes
        dureeTR=dureeTR_Initiale
        #déplacement des tourbillons
        Triangles = [TR1,TR2]
        images=[imgTR1,imgTR2]
        oldcoordTR = [getCelluleZoneUnique(TR1), getCelluleZoneUnique(TR2)]
        #coordonnées des nappes
        coord_nappes = []
        for i in range(len(entitesMobiles)) :
            if typesEntiteMobile[i] == TYPE_NAPPE_HYDRO :
                coord_nappes.append(getCelluleEntiteMobile(i))
        newCoordTR = [getCoordAleatoire([ZN],True,1), getCoordAleatoire([ZN],True,1)] #nouvelles coordonnées des zones
        while newCoordTR[1]==newCoordTR[0] : #faire en sorte que les deux zones n'aient pas les memes nouvelles coordonnées
            newCoordTR[1]=getCoordAleatoire([ZN],True,1)
        while newCoordTR in coord_nappes : #s'assurer que les nouvelles zones ne soient pas sur des nappes
            newCoordTR = [getCoordAleatoire([ZN],True,1), getCoordAleatoire([ZN],True,1)]
        for i in range (2) :
            matValCarteN1[oldcoordTR[i][1]][oldcoordTR[i][0]] = ZN
            matValCarteN1[newCoordTR[i][1]][newCoordTR[i][0]] = Triangles[i]
            gestionCanvas.itemconfig(matImgCarteN1[oldcoordTR[i][1]][oldcoordTR[i][0]],image = imgZN)
            gestionCanvas.itemconfig(matImgCarteN1[newCoordTR[i][1]][newCoordTR[i][0]],image = images[i])
    
    if dde_arret == False :#Tant que le simulateur ne doit pas être arrêté
        dureeSimulation+=tpsRafraichissement
        fen_princ.after(int(1000*tpsRafraichissement), gestion_deplacements)#Patienter 100ms afin d'appeler à nouveau cette même fonction (récursivité)
        tempsdejeu()
    else:
        dde_arret = False #Arrêt pris en compte et réinitialisé
        etat_actif_depl_anim = False #Animation désactivée
        
"""        
  Obj: Retourner la distance entre deux endroits
"""      
def distance(pLaby, pValsDisponibles,xDepart,yDepart,xArrivee,yArrivee):
    global matValCarteN1
    
    defaultVal = len(pLaby[0])*len(pLaby)
    distance=np.copy(pLaby)
    for i in range(len(pLaby)):
        for j in range(len(pLaby[0])) :
            distance[i][j]=defaultVal
    distance[xDepart][yDepart]=0#Position initiale

    # voisins connexite 4
    voisins=[[0,1],[0,-1],[1,0],[-1,0]]

    # tant que non fini
    fini = False
    indice = 0

    while (not fini) :
        # remet fini a vrai
        fini = True

        for i in range(1,len(pLaby)-1):
            for j in range(1,len(pLaby[0])-1):
                # si case est taggue avec le bon indice

                if distance[i][j]==indice:
                    # pour chaque voisin
                    for v in voisins:
                        # coordonnes du voisin
                        voisinX=i+v[0]
                        voisinY=j+v[1]
                        # si case a une valeur autorisée
                        # si case non calculée
                        #Les coordonnées de la matrice pLaby sont inversés car la matrice est utilisée autrement
                        if (pLaby[voisinY][voisinX] in pValsDisponibles) and distance[voisinX][voisinY]==defaultVal:
                            # tague
                            distance[voisinX][voisinY] = indice +1
                            # fini est faux
                            fini = False     
        # decale indice
        indice = indice+1

    return distance[xArrivee][yArrivee]
        
"""
Obj : Calculer pour le navire OP s'il est plus rapide d'utiliser le triangle des bermudes pour aller à une destination    
"""    
def meilleurTrajet(pValsDisponibles,xDepart, yDepart, xArrivee, yArrivee) :
    
    global zonesNaviguables
    
    coord_TR1 = getCelluleZoneUnique(TR1)
    coord_TR2 = getCelluleZoneUnique(TR2)
    distanceTR1 = distance(matValCarteN1,pValsDisponibles,xDepart, yDepart, coord_TR1[0], coord_TR1[1])
    distanceTR2 = distance(matValCarteN1, pValsDisponibles,xDepart, yDepart, coord_TR2[0], coord_TR2[1])
    distanceCible = distance(matValCarteN1, pValsDisponibles,xDepart, yDepart, xArrivee, yArrivee)
        
    if distanceTR1 + distance(matValCarteN1, pValsDisponibles, coord_TR2[0], coord_TR2[1], xArrivee, yArrivee) < distanceCible :
        return getCelluleZoneUnique(TR1)
    elif distanceTR2 + distance(matValCarteN1, pValsDisponibles, coord_TR1[0], coord_TR1[1], xArrivee, yArrivee) < distanceCible :
        return getCelluleZoneUnique(TR2)
    else :
        zonesNaviguables.remove(TR1)
        zonesNaviguables.remove(TR2)
        return [xArrivee, yArrivee]
            
"""
Obj: Gestion de la logique de déplacement des ennemis
Param :
    pNoEntiteMobile : Identifiant du navire concerné
"""
def chgtDirectionOP(pNoEntiteMobile):
    global vitX, vitY,typesEntiteMobile, coord_iEntitesMobiles, coord_jEntitesMobiles, matValCarteN1, zonesNaviguables
    #Tirage aléatoire d'un pourcentage de la direction
    if (typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_PETROL): #Si c'est le navire OP
        if (etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MAX): #Si le navire est chargé
            coordCible=getCelluleZoneUnique(BP)
        else:
            coordCible=getCelluleZoneUnique(PP)
            
        zonesNaviguables = [ZN, BP, PP, TR1, TR2]
            
        coord_actuelles = getCelluleEntiteMobile(pNoEntiteMobile)
        
        coordCible = meilleurTrajet(zonesNaviguables, coord_actuelles[0], coord_actuelles[1], coordCible[0], coordCible[1])
            
        #Calcule les nouvelles coordonnées avec l'algorithme de Lee
        nouvelles_coordonnees = calculLaby(matValCarteN1, zonesNaviguables, coordCible[0], coordCible[1], coord_actuelles[0], coord_actuelles[1])
        
        if len(nouvelles_coordonnees)==0 : #bateau bloqué
            direction = random.randint(1,4)
        
            #if (vitX[pNoEntiteMobile]==0 and vitY[pNoEntiteMobile]==0): #Changement de direction si nous sommes à l'arrêt
            if direction == 1 :#25% de chance qu'il parte à droite
                nouvelles_coordonnees=(1,0)

            elif direction==2 :#25% de chance qu'il parte à gauche
                nouvelles_coordonnees=(-1,0)

            elif direction==3 :#25% de chance qu'il parte en bas
                nouvelles_coordonnees=(0,1)

            else:# de 75% et 100% inclus
                nouvelles_coordonnees=(0,-1) #en haut
        
        #Affecte la direction au bateau
        vitX[pNoEntiteMobile] = nouvelles_coordonnees[0]*VIT_MAX_OrgaPetrole
        vitY[pNoEntiteMobile] = nouvelles_coordonnees[1]*VIT_MAX_OrgaPetrole
        
    else:
        direction = random.randint(1,100)
    
        #if (vitX[pNoEntiteMobile]==0 and vitY[pNoEntiteMobile]==0): #Changement de direction si nous sommes à l'arrêt
        if direction <= 2 :#25% de chance qu'il parte à droite
            vitX[pNoEntiteMobile] = VIT_MAX_OrgaPetrole
            vitY[pNoEntiteMobile] = 0

        elif direction <= 4 :#25% de chance qu'il parte à gauche
            vitX[pNoEntiteMobile] = -VIT_MAX_OrgaPetrole
            vitY[pNoEntiteMobile] = 0

        elif direction <= 6 :#25% de chance qu'il parte en bas
            vitX[pNoEntiteMobile] = 0
            vitY[pNoEntiteMobile] = VIT_MAX_OrgaPetrole

        elif direction <= 8:# de 75% et 100% inclus
            vitX[pNoEntiteMobile] = 0#25% de chance qu'il parte en haut
            vitY[pNoEntiteMobile] = -VIT_MAX_OrgaPetrole


"""
Obj: Gère la position après téléportation des objets dans les triangles des bermudes
Param :
    pNoEntiteMobile : Identifiant du navire concerné
    direction: direction du navire avant d'entrer dans le tourbillon
    tourbillon: tourbillon dans lequel est entré le navire

"""
def teleportation_tourbillon(pNoEntiteMobile, tourbillon) :
    global vitX, vitY,coord_iEntitesMobiles,coord_jEntitesMobiles
    
    if tourbillon==TR1 : #prend les coordonnées du tourbillon opposé
        coord_TRopps = getCelluleZoneUnique(TR2)
    else :
        coord_TRopps = getCelluleZoneUnique(TR1)
    
    if (vitX[pNoEntiteMobile]>0) :#si bateau de déplace vers la droite
        if coord_TRopps[0] != longueur-1 : #si tourbillon opposé n'est pas tout à droite
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]+1
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]
        else :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]-1
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]
            pilotage(pNoEntiteMobile,-VIT_MAX_OrgaMaritime,0)
    elif (vitX[pNoEntiteMobile]<0) :
        if coord_TRopps[0] != 1 :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]-1
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]
        else :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]+1
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]
            pilotage(pNoEntiteMobile,VIT_MAX_OrgaMaritime,0)
    elif (vitY[pNoEntiteMobile]<0) :
        if coord_TRopps[1] != 1 : #si le tourbillon opposé n'est pas tout en haut
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]-1
        else :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]+1
            pilotage(pNoEntiteMobile,0,VIT_MAX_OrgaMaritime)
    else :
        if coord_TRopps[1] != largeur - 1 :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]+1
        else :
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_TRopps[0]
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_TRopps[1]-1
            pilotage(pNoEntiteMobile,0, -VIT_MAX_OrgaMaritime)

"""
Obj: Gestion des déplacements de chaque navire
Param :
    pNoEntiteMobile : Identifiant du navire concerné

"""
def deplacement(pNoEntiteMobile):
    global entitesMobiles, vitX, vitY,coord_iEntitesMobiles,coord_jEntitesMobiles,typesEntiteMobile,etats_chargement,budgetOM,budgetOP
    
    
    #2.2 Correction Naviguation OP ++
    #Relancer les navires ennemis
    if (typesEntiteMobile[pNoEntiteMobile]!=TYPE_ORGA_MARITIME):
        chgtDirectionOP(pNoEntiteMobile)
    #2.2 Correction Naviguation OP--
    
    
    #Cas de changement d'axe de direction > Réaligner l'ancien
    if (vitX[pNoEntiteMobile]!=0):
        coord_jEntitesMobiles[pNoEntiteMobile]=round(coord_jEntitesMobiles[pNoEntiteMobile])
    else:#vitY!=0
        coord_iEntitesMobiles[pNoEntiteMobile]=round(coord_iEntitesMobiles[pNoEntiteMobile])
    
    #Incrémentation des coordonnées en fonction de la vitesse du navire
    coord_iEntitesMobiles[pNoEntiteMobile]+=vitX[pNoEntiteMobile]
    coord_jEntitesMobiles[pNoEntiteMobile]+=vitY[pNoEntiteMobile]    
    
    #identification des coordonnées de la cellule sur laquelle le navire s'engage 
    if (vitX[pNoEntiteMobile]>0 or vitY[pNoEntiteMobile]>0):
        coord_iEntiteMobile_matCarte=math.ceil(coord_iEntitesMobiles[pNoEntiteMobile])
        coord_jEntiteMobile_matCarte=math.ceil(coord_jEntitesMobiles[pNoEntiteMobile])
    else:
        coord_iEntiteMobile_matCarte=math.floor(coord_iEntitesMobiles[pNoEntiteMobile])
        coord_jEntiteMobile_matCarte=math.floor(coord_jEntitesMobiles[pNoEntiteMobile])
    
    #identification du type de décor présent sur cette cellule
    typeCarte=(matValCarteN1[coord_jEntiteMobile_matCarte][coord_iEntiteMobile_matCarte])
    
    #2.2 Correction Naviguation OP ++
    #Relancer les navires ennemis
    #if (typesEntiteMobile[pNoEntiteMobile]!=TYPE_ORGA_MARITIME):
    #    chgtDirectionOP(pNoEntiteMobile)
    #2.2 Correction Naviguation OP--
    
    if (typeCarte>=ZT) or (typeCarte==(BM or TR1 or TR2) and typesEntiteMobile[pNoEntiteMobile]==TYPE_NAPPE_HYDRO) or (typeCarte==PP and typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_MARITIME):#Cas de collision avec des zones non naviguables
        #Repositionnement du navire
        if (vitX[pNoEntiteMobile]>0):
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_iEntiteMobile_matCarte-1
        elif (vitX[pNoEntiteMobile]<0):
            coord_iEntitesMobiles[pNoEntiteMobile]=coord_iEntiteMobile_matCarte+1
        elif (vitY[pNoEntiteMobile]>0):
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_jEntiteMobile_matCarte-1
        elif (vitY[pNoEntiteMobile]<0):
            coord_jEntitesMobiles[pNoEntiteMobile]=coord_jEntiteMobile_matCarte+1
        
        #Arrêt du navire
        vitX[pNoEntiteMobile]=0
        vitY[pNoEntiteMobile]=0
        
    #Cas de la nappe d'hydrocarbure arrivant dans une zone protégée
    elif (typeCarte==ZP and typesEntiteMobile[pNoEntiteMobile]==TYPE_NAPPE_HYDRO and etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MAX):
            #Changer le statut de la cible
            matValCarteN1[coord_jEntiteMobile_matCarte][coord_iEntiteMobile_matCarte]=ZN
            #Modifier l'image
            gestionCanvas.itemconfig(matImgCarteN1[coord_jEntiteMobile_matCarte][coord_iEntiteMobile_matCarte], 
                                     image = imgZN)
            #mise à jour du budget            
            budgetOM=int(budgetOM)-tarifDEGAT
            lblBudgetOM.config(text = "Budget OM : "+str(budgetOM))
    #Cas de l'arrivée d'un navire de l'OM chargée à son port
    elif (typeCarte==BM and typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_MARITIME and etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MAX):
            #Déchargement du navire de l'OM
            etats_chargement[pNoEntiteMobile]=ETAT_CHARGEMENT_MIN
            gestionCanvas.itemconfig(entitesMobiles[pNoEntiteMobile],image = imgBateauOMempty)
            #incrémentation du budget            
            budgetOM=int(budgetOM)+tarifTRAITEMENT
            lblBudgetOM.config(text = "Budget OM : "+str(budgetOM))

    #Cas de l'arrivée d'un navire de l'OP vide à la plateforme pétrolière
    elif (typeCarte==PP and typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_PETROL and etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MIN):
            #Chargement du navire de l'OP
            etats_chargement[pNoEntiteMobile]=ETAT_CHARGEMENT_MAX
            gestionCanvas.itemconfig(entitesMobiles[pNoEntiteMobile],image = imgBateauOPfull)
            creationEntiteMobile(TYPE_NAPPE_HYDRO)
            
    #Cas de l'arrivée d'un navire de l'OP chargée à son port
    elif (typeCarte==BP and typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_PETROL and etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MAX):
            #Déchargement du navire de l'OP
            etats_chargement[pNoEntiteMobile]=ETAT_CHARGEMENT_MIN
            gestionCanvas.itemconfig(entitesMobiles[pNoEntiteMobile],image = imgBateauOPempty)
            #incrémentation du budget            
            budgetOP=int(budgetOP)+tarifVENTE
            lblBudgetOP.config(text = "Budget OP : "+str(budgetOP))
            
    #Cas où un navire entre en collision avec le 1er triangle des Bermudes
    elif (typeCarte==TR1) :     
        teleportation_tourbillon(pNoEntiteMobile, TR1)
        
    #Cas où un navire entre en collision avec le 2ème triangle des Bermudes
    elif (typeCarte==TR2) :     
        teleportation_tourbillon(pNoEntiteMobile, TR2)

    #Recherche de collision entre entites mobiles
    for a in range(0,len(entitesMobiles)):
        #Cas de l'interception de la nappe d'hydrocarbure a par le navire de l'OM pNoEntiteMobile
        if (typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_MARITIME and typesEntiteMobile[a]==TYPE_NAPPE_HYDRO):
            if (getCelluleEntiteMobile(a)==getCelluleEntiteMobile(pNoEntiteMobile)):
                if (etats_chargement[pNoEntiteMobile]==ETAT_CHARGEMENT_MIN and etats_chargement[a]==ETAT_CHARGEMENT_MAX):
                    #Disparition de la nappe hydrocarbure
                    etats_chargement[a]=ETAT_CHARGEMENT_MIN
                    vitX[a]=0
                    vitY[a]=0
                    gestionCanvas.tag_lower(entitesMobiles[a])
                    budgetOP=int(budgetOP)-tarifSANCTION
                    lblBudgetOP.config(text = "Budget OP : "+str(budgetOP))
                    #Chargement du navire de l'OM
                    etats_chargement[pNoEntiteMobile]=ETAT_CHARGEMENT_MAX
                    gestionCanvas.itemconfig(entitesMobiles[pNoEntiteMobile],image = imgBateauOMfull)

    #Potentielle victoire et défaite
    if (typesEntiteMobile[pNoEntiteMobile]==TYPE_ORGA_MARITIME):
        VictoireDefaite()
    
    #Repositonnement de l'image du navire en fonction de ses nouvelles coordonnées
    gestionCanvas.coords(entitesMobiles[pNoEntiteMobile],coord_iEntitesMobiles[pNoEntiteMobile]*LARG_CASE,coord_jEntitesMobiles[pNoEntiteMobile]*HAUT_CASE)

"""
Obj: Réinitiaisation toutes les positions et les vitesses et arrêt des animations et déplacements
"""
def depart():

    global vitX, vitY,typesEntiteMobile,dde_arret,etat_actif_depl_anim,budgetOM,budgetOP,etats_chargement, pseudo, btnArret, debutJeu, record_existe, budgetmax, joueurmax
    
    lblSoustitre.config(text="")
    
    #mise a jour du record affiché lorsqu'une partie est relancée
    if record_existe :  #si des records sont enregistrés dans records.txt
        lblRecord.config(text=f"Record : {budgetmax} par {joueurmax}") 
    else :
        lblRecord.config(text="Pas de record enregistré") 
    
    if (etat_actif_depl_anim==False):
        #Annulation de la vitesse en cours
        for i in range (len(vitX)):
            vitX[i]=0
        for i in range (len(vitY)):
            vitY[i]=0
        
        #Réinitialisation des états de fonctionnement
        for i in range (len(etats_chargement)):
            if (typesEntiteMobile[i]==TYPE_NAPPE_HYDRO):
                etats_chargement[i]=ETAT_CHARGEMENT_MAX
            else:
                etats_chargement[i]=ETAT_CHARGEMENT_MIN
        #lblEtat.config(text = "Etat : "+str(etats_chargement[0])+"%")
    
        #Arrêt des animations et déplacement
        dde_arret = False
        etat_actif_depl_anim = True

        #2.1 Supression des Zones Nappes Hydro++
        nbNappesHydrocarbures=len(entitesMobiles)-(nbNavireOrgaMaritime+nbNavireOrgaPetroliere)
        for i in range(nbNappesHydrocarbures):
            coord_iEntitesMobiles_Init.pop(-1)
            coord_jEntitesMobiles_Init.pop(-1)
            coord_iEntitesMobiles.pop(-1)
            coord_jEntitesMobiles.pop(-1)
            vitX.pop(-1)
            vitY.pop(-1)
            gestionCanvas.delete(entitesMobiles[-1])
            entitesMobiles.pop(-1)

        #2.1 Supression des Zones Nappes Hydro--

    
        #Repositionnement aux valeurs initiales        
        for noEntiteMobile in range(0,len(entitesMobiles)):  
            coord_iEntitesMobiles[noEntiteMobile]=coord_iEntitesMobiles_Init[noEntiteMobile]
            coord_jEntitesMobiles[noEntiteMobile]=coord_jEntitesMobiles_Init[noEntiteMobile]
            gestionCanvas.coords(entitesMobiles[noEntiteMobile],
                                 coord_iEntitesMobiles[noEntiteMobile]*LARG_CASE,
                                 coord_jEntitesMobiles[noEntiteMobile]*HAUT_CASE)
            if (typesEntiteMobile[noEntiteMobile]==TYPE_ORGA_MARITIME):
                gestionCanvas.itemconfig(entitesMobiles[noEntiteMobile],image = imgBateauOMempty)
            elif (typesEntiteMobile[noEntiteMobile]==TYPE_ORGA_PETROL):
                gestionCanvas.itemconfig(entitesMobiles[noEntiteMobile],image = imgBateauOPempty)
            if (typesEntiteMobile[noEntiteMobile]!=TYPE_ORGA_MARITIME):
                chgtDirectionOP(noEntiteMobile)
        
        #initialisation du budget            
        budgetOM=budgetOM_INIT
        budgetOP=budgetOP_INIT
        lblBudgetOM.config(text = "Budget OM : "+str(budgetOM))
        lblBudgetOP.config(text = "Budget OP : "+str(budgetOP))
        #initialisation de message de victoire & défaite
        lblMessage.config(text="")
        
        #sauvegarde du pseudo
        pseudo = lblPseudo.get("1.0", END).strip()
        
        entrerPseudo.pack_forget()
        lblPseudo.pack_forget()
        btnInit.pack_forget() #fais disparaitre le bouton start
        #fais apparaitre bouton stop
        btnArret = Button(zoneBtn, text="STOP", fg="yellow", bg="red", command=arret)
        btnArret.pack(fill=X)
        
        CreationImagesCarte()
        
        debutJeu = datetime.now() #sauvegarde de l'heure de début de jeu
        
        gestion_deplacements()

"""
Obj: Reprend une partie en cours sans la redémarrer
"""
def reprendre():
    global dde_arret,etat_actif_depl_anim, btnArret
        
    if (etat_actif_depl_anim==False and (budgetOP and budgetOM)>=0):
        #Mise à jour de la variale globale utilisée dans les déplacements
        dde_arret = False
        etat_actif_depl_anim=True
        
        #disparation des bouton pour reprendre et recommencer la partie
        btnReprendre.pack_forget()
        btnInit.pack_forget()
        #apparition du bouton pour stopper la partie
        btnArret = Button(zoneBtn, text="STOP", fg="yellow", bg="red", command=arret)
        btnArret.pack(fill=X)
        
        gestion_deplacements()
    

"""
Obj: Arrêt des animations et déplacements sans repositionner
"""
def arret():
    global dde_arret,etat_actif_depl_anim, btnInit, btnReprendre
        
    if (etat_actif_depl_anim==True):
        #Mise à jour de la variale globale utilisée dans les déplacements
        dde_arret = True
        etat_actif_depl_anim=False
    
        btnArret.pack_forget() #disparation du bouton pour arreter la partie
        #apparition des boutons pour reprendre et recommencer la partie
        btnReprendre = Button(zoneBtn, text="REPRENDRE", fg="yellow", bg="green", command=reprendre)
        btnReprendre.pack(fill=X)
        btnInit = Button(zoneBtn, text="RECOMMENCER", fg="yellow", bg="gray", command=lambda:[depart(),btnReprendre.pack_forget()])
        btnInit.pack(fill=X)

"""
Obj: Verification des conditions de Victoire et de Défaite
Dans le cas de victoire comme de défaite, le simulateur sera arrêté et un message mis à jour
"""
def VictoireDefaite():
    global matValCarteN1, listeScores, budgetmax, joueurmax, record_existe
    
    nbZonesDisponibles=0
    for i in range(len(matValCarteN1)):
        for j in range(len(matValCarteN1[i])):
            if (matValCarteN1[j][i]==ZN and (len(voisinsDisponibles(matValCarteN1,[ZN],j,i))==8)):
                nbZonesDisponibles+=1
                
    if (nbZonesDisponibles==0) or (budgetOP<0) : #victoire
        arret()
        btnReprendre.pack_forget()
        lblMessage.config(text="Victoire",fg='#0f0')
        if path.getsize("records.txt") > 0 :
            if budgetOM>budgetmax :     #meilleur score
                lblSoustitre.config(text="Nouveau record !",fg='DodgerBlue4')
                budgetmax = budgetOM
                joueurmax = pseudo
            else :
                #recherche de la position du budget par rapport aux autres
                i = 1
                pasfini=True
                while pasfini :
                    npscores=np.array(listeScores)
                    if len(npscores)==0 or budgetOM > np.max(npscores)  :
                        lblSoustitre.config(text=f"{i}ème meilleur budget !",fg='DodgerBlue4')
                        pasfini=False
                    else :
                        imax = np.argmax(npscores)
                        listeScores.pop(imax)
                        i+=1               
        record_existe=True
        fichierRecords = open("records.txt", "a")
        fichierRecords.write(f"{pseudo}:{budgetOM}: \n")
        fichierRecords.close()
        
    elif budgetOM<0: #défaite
        arret()
        btnReprendre.pack_forget()
        lblMessage.config(text="Défaite",fg='#f00')

"""
Obj: Créer ou Recréer les images du décor
"""
def CreationImagesCarte():
    global matValCarteN1,matImgCarteN1
    
    #Suppression de toutes les images de décor déjà présentes (cas de redémarrage)
    for imgCarteLigne in matImgCarteN1:
        for j in imgCarteLigne:
            gestionCanvas.delete(j)
    matImgCarteN1.clear()
    
    #réinitialisation des valeurs de la matrice
    matValCarteN1=np.copy(matValCarteN1_initial)
    
    #Création
    for i in range(len(matValCarteN1)):
        imgCarteLigne=[]
        for j in range(len(matValCarteN1[i])):
            if (matValCarteN1[i][j]==ZN):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZN,anchor=NW))
            elif (matValCarteN1[i][j]==ZP):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZP,anchor=NW))
            elif (matValCarteN1[i][j]==ZT):
                if i==0 : #si zt tout en haut (bordure)
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTbc,anchor=NW))
                elif i==largeur-1 :
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZThc,anchor=NW))
                elif j==0  :
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTdc,anchor=NW))
                elif j==longueur-1 :
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTgc,anchor=NW))
                elif matValCarteN1[i][j+1] != ZT  : #si pas de zt a droite
                    if matValCarteN1[i+1][j] != ZT :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTbd,anchor=NW))
                    elif matValCarteN1[i-1][j] != ZT :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZThd,anchor=NW))
                    else :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTdc,anchor=NW))
                elif matValCarteN1[i][j-1] != ZT  : #si pas de zt a gauche
                    if matValCarteN1[i+1][j] != ZT :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTbg,anchor=NW))
                    elif matValCarteN1[i-1][j] != ZT :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZThg,anchor=NW))
                    else :
                        imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTgc,anchor=NW))
                elif matValCarteN1[i-1][j] != ZT  : #si pas de zt en haut
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZThc,anchor=NW))
                elif matValCarteN1[i+1][j] != ZT  : #si pas de zt en bas
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZTbc,anchor=NW))
                else : 
                    imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgZT,anchor=NW))
            elif (matValCarteN1[i][j]==BP):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgBP,anchor=NW))
            elif (matValCarteN1[i][j]==PP):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgPP,anchor=NW))
            elif (matValCarteN1[i][j]==BM):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgBM,anchor=NW))
            elif (matValCarteN1[i][j]==TR1):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgTR1,anchor=NW))
            elif (matValCarteN1[i][j]==TR2):
                imgCarteLigne.append(gestionCanvas.create_image(j*LARG_CASE, i*HAUT_CASE, image=imgTR2,anchor=NW))
            gestionCanvas.tag_lower(imgCarteLigne[-1])#v0.5
        matImgCarteN1.append(imgCarteLigne)
        
#Déterminer les zones naviguables autours de la position actuelle
#Args - pLaby : Matrice de la zone
#Args - pValsObstacles : Liste des valeurs considérées comme non naviguables
#Args - pX,pY : coordonnées de la zone auour l'analyse sera effectuée 
#Retour - Liste des voisins
def voisinsDisponibles(pLaby,pValsDisponibles,pX,pY):

    voisinsDisponibles=[]
    # voisins connexite 8
    voisins=[[0,1],[0,-1],[1,0],[-1,0],[1,1],[-1,1],[-1,-1],[1,-1]]
    for v in voisins:
        # coordonnees du voisin
        voisinX=pX+v[0]
        voisinY=pY+v[1]
        if pLaby[voisinX][voisinY] in pValsDisponibles:
            voisinsDisponibles.append([voisinX,voisinY])
            
    return voisinsDisponibles
    
"""
Obj: Actualise le temps de jeu
"""
def tempsdejeu():
    global lblTpsJeu
    
    temps = str(datetime.now() - debutJeu).split('.')[0]
    lblTpsJeu.configure(text=f"Temps de jeu : {temps}")


"""
Obj: ferme le menu et lance le jeu après avoir appuyé sur le bouton du menu
"""
def lancerJeu () :
    global jouer
    
    jouer = True
    fen_menu.destroy()
    
  
"""
Obj : afficher une fenêtre avec le tutoriel du jeu
"""    
def tuto():
    
    fen_tuto = Toplevel(fen_menu)  
    fen_tuto.title("Tutoriel OceanWar")
    fen_tuto.geometry("1280x720")
    fen_tuto.config(background='light sea green')

    frameTuto = Frame(fen_tuto, bg='light sea green')
    frameTuto.pack(expand=YES)

    texte_tuto = f"""
Objectifs du jeu :
- Récupérez les nappes d’hydrocarbures relâchées par les plateformes pétrolières et ramenez les à votre port. 
- Empêchez les nappes d'hydrocarbure de détruire les zones protégées sous peine de pénalité.

Contrôles :
- Flèches directionnelles : Déplacement du navire
- Touche P : Déplacer la plateforme pétrolière
- Touche N : Ramasser automatiquement une nappe d'hydrocarbure
- Touche V : Ajouter une nouvelle zone protégée

Règles :
- La plateforme pétrolière se déplace toutes les {dureePP_Initiale} secondes.
- Une zone protégée apprait toutes les {dureeZP_Initiale} secondes.
- Deux tourbillons (triangles des bermudes) permettent aux navires de se téléporter entre les tourbillons.
Ces zones bougent toutes les {dureeTR_Initiale} secondes sur la carte.

Conditions de victoire :
- Lorsque le navire ennemi (OP) a un budget négatif.
- Lorsque suffisament de zones protégées sont présentes sur la carte.
    """
    
    labelTuto = Label(frameTuto, text=texte_tuto, font=("Helvetica", 16), bg = 'light sea green')
    labelTuto.pack()

    bouton_fermer = Button(frameTuto, text="Fermer", command=fen_tuto.destroy,font=("Helvetica", 20), width=30)
    bouton_fermer.pack(pady=10)
    
    fen_tuto.mainloop()
    
# ----------------------------------------------------------------
# Corps du programme
# ----------------------------------------------------------------

jouer = False 

fen_menu = Tk()
fen_menu.title("Ocean War")
fen_menu.geometry("900x700")#Dimensions de la fenêtre
fen_menu.minsize(450,350)
fen_menu.config(background='light sea green')

texteMenu = Frame(fen_menu, bg='light sea green')
texteMenu.pack(expand=YES)

titreMenu = Label(texteMenu, text="PROJET OCEANWAR", font=("Helvetica", 50, "bold"),
bg="light sea green")
titreMenu.pack()

#Boutons du menu
boutonLancer = Button(texteMenu, command=lancerJeu, text="Lancer le jeu",  font=("Helvetica", 20, "bold"), bg='gray90', width=30)
boutonLancer.pack(pady = 20)
boutonTuto = Button(texteMenu, command=tuto, text="Tutoriel",  font=("Helvetica", 20, "bold"), bg='gray90', width=30)
boutonTuto.pack()

credit = Label(fen_menu, text="par David RAJAONARIVELO", font=("Helvetica", 15), bg="light sea green")
credit.pack()

fen_menu.mainloop()

if jouer : #si le bouton pour lancer le jeu a été appuyé

    fen_princ = Tk()
    fen_princ.title("Ocean War")
    fen_princ.geometry("900x700")#Dimensions de la fenêtre
    fen_princ.minsize(450,350)
    fen_princ.bind("<Key>",evenements)#Définition de la fonction de gestion des évènements clavier

    #Paramétrage du Canvas
    gestionCanvas = Canvas(fen_princ, width=LARG_CANVAS, height=HAUT_CANVAS, bg='ivory', bd=0, highlightthickness=0)
    gestionCanvas.grid(row=0,column=0, padx=10,pady=10)
    
    #Affichage des différents types de zone
    imgZN=PhotoImage(file = ("img/ocean40.gif"),master=fen_princ)
    imgZP=PhotoImage(file = ("img/protection40.gif"),master=fen_princ)
    imgZT=PhotoImage(file = ("img/terrainCC40.gif"),master=fen_princ)
    imgZTbd=PhotoImage(file = ("img/terrainBD40.gif"),master=fen_princ)
    imgZTbg=PhotoImage(file = ("img/terrainBG40.gif"),master=fen_princ)
    imgZTbc=PhotoImage(file = ("img/terrainCB40.gif"),master=fen_princ)
    imgZTdc=PhotoImage(file = ("img/terrainCD40.gif"),master=fen_princ)
    imgZTgc=PhotoImage(file = ("img/terrainCG40.gif"),master=fen_princ)
    imgZThc=PhotoImage(file = ("img/terrainCH40.gif"),master=fen_princ)
    imgZThd=PhotoImage(file = ("img/terrainHD40.gif"),master=fen_princ)
    imgZThg=PhotoImage(file = ("img/terrainHG40.gif"),master=fen_princ)
    imgBP=PhotoImage(file = ("img/port40red.gif"),master=fen_princ)
    imgPP=PhotoImage(file = ("img/platform40.gif"),master=fen_princ)
    imgBM=PhotoImage(file = ("img/port40green.gif"),master=fen_princ)
    imgTR1=PhotoImage(file = ("img/triangleBermudesA40.gif"), master=fen_princ)
    imgTR2=PhotoImage(file = ("img/triangleBermudesB40.gif"), master=fen_princ)
    
    matImgCarteN1 = []
    
    #Création et positionnement des images du décor en fonction des valeurs de matValCarteN1
    CreationImagesCarte()
    
    #Images utilisées pour l'affichage des navires
    imgBateauOMfull=PhotoImage(file = ("img/bateauOMI40full.gif"),master=fen_princ)
    imgBateauOMempty=PhotoImage(file = ("img/bateauOMI40empty.gif"),master=fen_princ)
    imgZH=PhotoImage(file = ("img/hydrocarbure40a.gif"),master=fen_princ)
    imgBateauOPfull=PhotoImage(file = ("img/bateauOPEP40full.gif"),master=fen_princ)
    imgBateauOPempty=PhotoImage(file = ("img/bateauOPEP40empty.gif"),master=fen_princ)
    
    #Création des navires de l'OMI
    nbNavireOrgaMaritime=1
    for i in range(nbNavireOrgaMaritime):
        creationEntiteMobile(TYPE_ORGA_MARITIME)
    
    #Création des navires de l'OP
    nbNavireOrgaPetroliere=1
    for i in range(nbNavireOrgaPetroliere):
        creationEntiteMobile(TYPE_ORGA_PETROL)
    
    #Création des nappes hydrocarbures 
    nbNappesHydrocarbures=1
    for i in range(nbNappesHydrocarbures):
        creationEntiteMobile(TYPE_NAPPE_HYDRO)
    
    #Zone dédiée aux boutons
    zoneBtn = Frame(fen_princ)
    zoneBtn.grid(row=0,column=1,ipadx=5)
    
    lblMessage = Label(zoneBtn, text="")
    Font_tuple = ("Comic Sans MS", 20, "bold")  
    lblMessage.configure(font = Font_tuple) 
    lblMessage.pack(fill=X)
    lblSoustitre = Label(zoneBtn, text="")
    Font_tuple2 = ("Comic Sans MS", 12, "bold")  
    lblSoustitre.configure(font = Font_tuple2) 
    lblSoustitre.pack(fill=X)
    
    lblTpsJeu = Label(zoneBtn, text="Temps de jeu : 0:00")
    lblTpsJeu.pack(fill=X)
    
    budgetmax=0
    joueurmax=""
    if path.getsize("records.txt") > 0 : #si le fichier n'est pas vide
        record_existe=True
        fichierRecords = open("records.txt", "r") #ouverture fichier des records budget
        listeJoueurs=[] #stockes les joueurs
        listeScores=[] #stocke les scores
        for line in fichierRecords :    #recherche du budget record enregistré dans le fichier
            score=re.split(":", line)
            listeJoueurs.append(score[0])
            listeScores.append(int(score[1]))
            if int(score[1]) > budgetmax :
                budgetmax = int(score[1])
                joueurmax = score[0]    
        lblRecord = Label(zoneBtn, text=f"Record : {budgetmax} par {joueurmax}")
        lblRecord.pack(fill=X)
        fichierRecords.close()
    else :    
        record_existe=False
        lblRecord = Label(zoneBtn, text=f"Pas de record enregistré")
        lblRecord.pack(fill=X)
    
    lblBudgetOM = Label(zoneBtn, text="Budget OM")
    lblBudgetOM.pack(fill=X)
    lblBudgetOP = Label(zoneBtn, text="Budget OP")
    lblBudgetOP.pack(fill=X)
    
    #Zone de texte pour entrer son pseudo
    entrerPseudo = Label(zoneBtn, text="Entrez votre pseudo :")
    entrerPseudo.pack(fill=X)
    lblPseudo = Text(zoneBtn, height=1, width=10, font=("Arial", 12))
    lblPseudo.pack(pady=10)
    
    #Bouton de départ
    btnInit = Button(zoneBtn, text="START", fg="yellow", bg="green", command=depart)
    btnInit.pack(fill=X)
    
    fen_princ.mainloop()
    
        
        
