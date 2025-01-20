import fitz

from PIL import Image
import cv2

import streamlit as st

import os
import io
import numpy as np
import json
from tqdm import tqdm
import time

from google.cloud import vision
import google.generativeai as genai

from prompt_templates import *
from utils import *

from google.oauth2 import service_account
import json

class ProcessImage:

    def __init__(self, verbose = 0):

        self.verbose = verbose

    def preprocess_img(self, img, scale = 3):

        if(self.verbose): print("Pre processing images...")
        img = np.array(img) # convert to numpy

        # scale the image
        new_height,new_width = img.shape[0]*scale, img.shape[1]*scale 
        img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
        
        return img

    def find_cntrs(self, img):
        
        if(self.verbose): print("Finding contours...")
        img_gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY) # grayscale
        ret, thresh2 = cv2.threshold(img_gray, 150, 255, cv2.THRESH_BINARY_INV) # filter with thresh
        
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (150,2))
        mask = cv2.morphologyEx(thresh2, cv2.MORPH_DILATE, kernel)

        contours = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = contours[0] if len(contours) == 2 else contours[1]

        return contours
    
    def crop_cntr_imgs(self, img, contours, crop_img_ht_thresh = 30):
        
        if(self.verbose): print("Cropping text areas in image based on contours...")
        cropped_images = []
        height,width = int(img.shape[0]), int(img.shape[1])
        # print(img.shape)

        for cntr in contours:
            x,y,w,h = cv2.boundingRect(cntr)
            if(h > crop_img_ht_thresh):
                cropped_images.append(img[max(0, y-15):min(y+h+15,height) , x: x+w, :])

        self.cropped_images = cropped_images
        return cropped_images

    def postprocess_img(self, img):

        if(self.verbose): print("Post processing images...")
        # Apply Gaussian Blur
        blurred = cv2.GaussianBlur(img, (9, 9), 10)

        # Create an unsharp mask
        unsharp_image = cv2.addWeighted(img, 1.5, blurred, -0.5, 0)
        
        return unsharp_image

    def img_to_bytes(self, img):

        if(self.verbose): print("Converting image to bytes...")
        success, encoded_image = cv2.imencode('.png', img)
        img_bytes = encoded_image.tobytes()

        return img_bytes
    
    def run(self, img):

        if(self.verbose): print("Extracting lines from image...")
        
        img = self.preprocess_img(img)

        # start_time = time.time()
        contours = self.find_cntrs(img)
        line_images = self.crop_cntr_imgs(img, contours)
        
        line_images_bytes = []

        # print("1", time.time() - start_time)
        for line_img in line_images:
            
            postprocessed_img = self.postprocess_img(line_img)
            img_bytes = self.img_to_bytes(postprocessed_img)
            line_images_bytes.append(img_bytes)

        return line_images_bytes