#!/usr/bin/env python3

import pandas as pd
import numpy as np
import os
import sys
import re
from collections import Counter
from typing import Dict, List, Tuple, Any, Optional

class ExactMatchAccommodationClassifier:
    """
    COMPLETE EXACT MATCH accommodation classifier with ALL RULES including NEW MOMRA/ISIC rules.
    """

    def __init__(self):
        # User's EXACT keywords from their provided code
        self.keyword_priority_en = {
            # Housing Accommodation (Priority 1)
            'Tourism Hospitality Activity': ('Housing Accommodation', 1),
            'Hotels': ('Housing Accommodation', 1),
            'Serviced Apartments': ('Housing Accommodation', 1),
            'Holiday Homes': ('Housing Accommodation', 1),
            'Chalets': ('Housing Accommodation', 1),
            'Inns': ('Housing Accommodation', 1),
            'Hotel Apartments': ('Housing Accommodation', 1),
            'Hotel Villas': ('Housing Accommodation', 1),
            'Temporary Hospitality Facilities': ('Housing Accommodation', 1),
            'Heritage Hotels': ('Housing Accommodation', 1),
            'Hotel': ('Housing Accommodation', 1),
            'Hotel-related': ('Housing Accommodation', 1),
            'Hotel-like': ('Housing Accommodation', 1),
            'For Hotels': ('Housing Accommodation', 1),
            'Inn': ('Housing Accommodation', 1),
            'For Inns': ('Housing Accommodation', 1),
            'Hostel': ('Housing Accommodation', 1),
            'Residences': ('Housing Accommodation', 1),
            'Housing': ('Housing Accommodation', 1),
            'Apartments': ('Housing Accommodation', 1),
            'Residential': ('Housing Accommodation', 1),
            'Residential Apartments': ('Housing Accommodation', 1),
            'Units': ('Housing Accommodation', 1),
            'Suites': ('Housing Accommodation', 1),
            'Resort': ('Housing Accommodation', 1),
            'alfunduqia': ('Housing Accommodation', 1),
            'stays': ('Housing Accommodation', 1),
            'funduq': ('Housing Accommodation', 1),
            'Apart-Hotel': ('Housing Accommodation', 1),
            'Aparthotel': ('Housing Accommodation', 1),
            'hotel': ('Housing Accommodation', 1),
            'Furnished': ('Housing Accommodation', 1),
            'hospitality': ('Housing Accommodation', 1),
            'lilwahadat': ('Housing Accommodation', 1),
            'almafrusha': ('Housing Accommodation', 1),
            'alsakania': ('Housing Accommodation', 1),
            'almakhduma': ('Housing Accommodation', 1),
            'Village': ('Housing Accommodation', 1),
            'Villas': ('Housing Accommodation', 1),
            'Compond': ('Housing Accommodation', 1),
            'hotal': ('Housing Accommodation', 1),
            'Muntajae': ('Housing Accommodation', 1),
            'Fndq': ('Housing Accommodation', 1),
            'Shalihat': ('Housing Accommodation', 1),
            'Lilshaqi Alsakaniih': ('Housing Accommodation', 1),
            'Lilaijnihih Almafrushuh': ('Housing Accommodation', 1),
            'Alfundqii': ('Housing Accommodation', 1),
            'Sakaniat Mafrusha': ('Housing Accommodation', 1),
            'Alfundaqia': ('Housing Accommodation', 1),
            'al founduqiah': ('Housing Accommodation', 1),
            'Lilshiqq Almikhdum': ('Housing Accommodation', 1),

            # Yearly/Monthly (Priority 2)
            'Monthly': ('yearly/monthly', 2),
            'Annually': ('yearly/monthly', 2),
            'And Annually': ('yearly/monthly', 2),
            'Month': ('yearly/monthly', 2),
            'Yearly': ('yearly/monthly', 2),
            'Monthly Annually': ('yearly/monthly', 2),
            'Monthly And Annually': ('yearly/monthly', 2),

            # DMC (Priority 3)
            'Agency': ('DMC', 3),
            'Travel and Tourism Agency': ('DMC', 3),
            'General Travel and Tourism Services': ('DMC', 3),
            'Tourism Trips Organization': ('DMC', 3),
            'Specialized Tourism Guide': ('DMC', 3),
            'Route-based Tourism Guide': ('DMC', 3),
            'Location-based Tourism Guide': ('DMC', 3),
            'Hospitality Facility Consulting': ('DMC', 3),
            'Travel and Tourism Consulting': ('DMC', 3),

            # Private (Priority 4)
            'balcony': ('Private', 4),
            'Private Accommodation': ('Private', 4),
            'Villa': ('Private', 4),
            'Private': ('Private', 4),
            'Room': ('Private', 4),
            'Studio': ('Private', 4),
            'Compound': ('Private', 4),
            'Rest House': ('Private', 4),
            'Building': ('Private', 4),
            'Apartment': ('Private', 4),
            'Suite': ('Private', 4),
            'Resthouse': ('Private', 4),
            'Conference': ('Private', 4),
            'Conference Hall': ('Private', 4),
            'Events': ('Private', 4),
            'Meeting': ('Private', 4),
            'Cottages': ('Private', 4),
            'Cottage': ('Private', 4),
            'check': ('Private', 4),
            'check in': ('Private', 4),
            'modren': ('Private', 4),
            'Mabaat': ('Private', 4),
            'Unit': ('Private', 4),
            'self-entry': ('Private', 4),
            'bedroom': ('Private', 4),
            'Bedroom': ('Private', 4),
            'self': ('Private', 4),
            'Pool': ('Private', 4),
            'bedrooms': ('Private', 4),
            'entry': ('Private', 4),
            'Bathroom': ('Private', 4),
            'bnbmehomes': ('Private', 4),
            'Beds': ('Private', 4),
            'Kitchen': ('Private', 4),
            'villla': ('Private', 4),
            'vilaa': ('Private', 4),
            'appartment': ('Private', 4),
            'building': ('Private', 4),

            # OTHER (Priority 5)
            'Farm': ('OTHER', 5),
            'Palace': ('OTHER', 5),
            'Office': ('OTHER', 5),
            'Shop': ('OTHER', 5),
            'Association': ('OTHER', 5),
            'Market': ('OTHER', 5),
            'Store': ('OTHER', 5),
            'Restaurant': ('OTHER', 5),
            'Buffet': ('OTHER', 5),
            'Cafe': ('OTHER', 5),
            'Hospital': ('OTHER', 5),
            'Pharmacy': ('OTHER', 5),
            'chalet': ('OTHER', 5),
        }

        # User's Arabic keywords
        self.keyword_priority_ar = {
            # Housing Accommodation (Priority 1)
            'نشاط الضيافة السياحي': ('Housing Accommodation', 1),
            'فنادق': ('Housing Accommodation', 1),
            'الشقق المخدومة': ('Housing Accommodation', 1),
            'بيوت العطلات': ('Housing Accommodation', 1),
            'الشاليهات': ('Housing Accommodation', 1),
            'النزل': ('Housing Accommodation', 1),
            'الشقق الفندقية': ('Housing Accommodation', 1),
            'المنتجعات': ('Housing Accommodation', 1),
            'الفلل الفندقية': ('Housing Accommodation', 1),
            'مرافق الضيافة المؤقتة': ('Housing Accommodation', 1),
            'الفنادق التراثية': ('Housing Accommodation', 1),
            'كمبوند': ('Housing Accommodation', 1),
            'كمباوند': ('Housing Accommodation', 1),
            'فندق': ('Housing Accommodation', 1),
            'الفندقيه': ('Housing Accommodation', 1),
            'فندقيه': ('Housing Accommodation', 1),
            'الفنادق': ('Housing Accommodation', 1),
            'للفنادق': ('Housing Accommodation', 1),
            'الفندقي': ('Housing Accommodation', 1),
            'هوتيل': ('Housing Accommodation', 1),
            'فندقي': ('Housing Accommodation', 1),
            'نزل': ('Housing Accommodation', 1),
            'للنزل': ('Housing Accommodation', 1),
            'فندف': ('Housing Accommodation', 1),
            'والفنادق': ('Housing Accommodation', 1),
            'فتدق': ('Housing Accommodation', 1),
            'اوتيل': ('Housing Accommodation', 1),
            'فنندق': ('Housing Accommodation', 1),
            'فن دق': ('Housing Accommodation', 1),
            'نزيل': ('Housing Accommodation', 1),
            'ف ن دق': ('Housing Accommodation', 1),
            'للشقق': ('Housing Accommodation', 1),
            'شقق': ('Housing Accommodation', 1),
            'لشقق': ('Housing Accommodation', 1),
            'والشقق': ('Housing Accommodation', 1),
            'وشقق': ('Housing Accommodation', 1),
            'الشقق': ('Housing Accommodation', 1),
            'المفروشه': ('Housing Accommodation', 1),
            'المخدومه': ('Housing Accommodation', 1),
            'مفروشه': ('Housing Accommodation', 1),
            'مفروش': ('Housing Accommodation', 1),
            'الفروشه': ('Housing Accommodation', 1),
            'مخدومه': ('Housing Accommodation', 1),
            'والمفروشه': ('Housing Accommodation', 1),
            'اقامه': ('Housing Accommodation', 1),
            'الاقامه': ('Housing Accommodation', 1),
            'مساكن': ('Housing Accommodation', 1),
            'سكنيه': ('Housing Accommodation', 1),
            'السكني': ('Housing Accommodation', 1),
            'المسكن': ('Housing Accommodation', 1),
            'اسكان': ('Housing Accommodation', 1),
            'المساكن': ('Housing Accommodation', 1),
            'السكنيه': ('Housing Accommodation', 1),
            'سكنية': ('Housing Accommodation', 1),
            'السكينه': ('Housing Accommodation', 1),
            'السكنيهالمفروشه': ('Housing Accommodation', 1),
            'رزيدنس': ('Housing Accommodation', 1),
            'فلل': ('Housing Accommodation', 1),
            'للفلل': ('Housing Accommodation', 1),
            'فيلات': ('Housing Accommodation', 1),
            'بيوت عطلات': ('Housing Accommodation', 1),
            'شاليهات': ('Housing Accommodation', 1),
            'منتجعات': ('Housing Accommodation', 1),
            'المنتجعات': ('Housing Accommodation', 1),
            'شالهيات': ('Housing Accommodation', 1),
            'اجنحه': ('Housing Accommodation', 1),
            'للاجنحه': ('Housing Accommodation', 1),
            'الاجنحه': ('Housing Accommodation', 1),
            'واجنحه': ('Housing Accommodation', 1),
            'والاجنحه': ('Housing Accommodation', 1),
            'أجنحة': ('Housing Accommodation', 1),
            'اجنحة': ('Housing Accommodation', 1),
            'للوحدات': ('Housing Accommodation', 1),
            'وحدات': ('Housing Accommodation', 1),
            'الوحدات': ('Housing Accommodation', 1),
            'للواحدات': ('Housing Accommodation', 1),
            'والوحدات': ('Housing Accommodation', 1),
            'الوحده': ('Housing Accommodation', 1),
            'للوحات': ('Housing Accommodation', 1),
            'لوحدات': ('Housing Accommodation', 1),
            'منتجع': ('Housing Accommodation', 1),
            'فندقية': ('Housing Accommodation', 1),
            'فندقيه': ('Housing Accommodation', 1),
            'الفندقية': ('Housing Accommodation', 1),
            'الفندقيه': ('Housing Accommodation', 1),
            'للأجنحة': ('Housing Accommodation', 1),
            'كرفانات': ('Housing Accommodation', 1),


            # Yearly/Monthly (Priority 2)
            'شهري': ('yearly/monthly', 2),
            'سنوي': ('yearly/monthly', 2),
            'وسنوي': ('yearly/monthly', 2),
            'شهرية': ('yearly/monthly', 2),
            'شهريه': ('yearly/monthly', 2),
            'سنويه': ('yearly/monthly', 2),
            'سنوية': ('yearly/monthly', 2),
            'سنة': ('yearly/monthly', 2),
            'سنه': ('yearly/monthly', 2),
            'شهر': ('yearly/monthly', 2),
            'شهري سنوي': ('yearly/monthly', 2),
            'شهري وسنوي': ('yearly/monthly', 2),
            'الشهرية والسنوية': ('yearly/monthly', 2),
            'الشهريه والسنويه': ('yearly/monthly', 2),
            'الشهري': ('yearly/monthly', 2),
            'السنوي': ('yearly/monthly', 2),

            # DMC (Priority 3)
            'للسفروالسياحة': ('DMC', 3),
            'للسفروالسياحه': ('DMC', 3),
            'للسفر و السياحة': ('DMC', 3),
            'للسفر و السياحه': ('DMC', 3),
            'للسفر ': ('DMC', 3),
            'للسفر والسياحة': ('DMC', 3),
            'للسفر والسياحه': ('DMC', 3),
            'سفر وسياحه': ('DMC', 3),
            'سفر وسياحة': ('DMC', 3),
            'وكالة سفر وسياحه': ('DMC', 3),
            'وكالة سفر وسياحة': ('DMC', 3),
            'خدمات سفر وسياحه عام': ('DMC', 3),
            'خدمات سفر وسياحة عام': ('DMC', 3),
            'تنظيم الرحلات السياحيه': ('DMC', 3),
            'تنظيم الرحلات السياحية': ('DMC', 3),
            'إرشاد سياحي متخصص': ('DMC', 3),
            'إرشاد سياحي مسار': ('DMC', 3),
            'إرشاد سياحي موقع': ('DMC', 3),
            'استشارات مرافق الضيافة': ('DMC', 3),
            'استشارات السفر والسياحة': ('DMC', 3),
            'استشارات مرافق الضيافه': ('DMC', 3),
            'استشارات السفر والسياحه': ('DMC', 3),
            'للسياحة والسفر': ('DMC', 3),
            'للسياحه والسفر': ('DMC', 3),
            'سياحة وسفر': ('DMC', 3),
            'سياحه وسفر': ('DMC', 3),
            'وكالة سياحه وسفر': ('DMC', 3),
            'وكاله سياحة وسفر': ('DMC', 3),
            'خدمات سياحه وسفر عام': ('DMC', 3),
            'خدمات سياحة وسفر عام': ('DMC', 3),
            'وكاله': ('DMC', 3),
            'وكالة': ('DMC', 3),

            # Private (Priority 4)
            'استيديو': ('Private', 4),
            'فيلا': ('Private', 4),
            'عزاب': ('Private', 4),
            'فله': ('Private', 4),
            'فلة': ('Private', 4),
            'ستديو': ('Private', 4),
            'للشقة': ('Private', 4),
            'للشقه': ('Private', 4),
            'استديو': ('Private', 4),
            'عمارة': ('Private', 4),
            'عمائر': ('Private', 4),
            'عماره': ('Private', 4),
            'غرفة': ('Private', 4),
            'غرفه': ('Private', 4),
            'شقة': ('Private', 4),
            'شقه': ('Private', 4),
            'اجنحت': ('Private', 4),
            'استوديو': ('Private', 4),
            'ستوديو': ('Private', 4),
            'غرفتين': ('Private', 4),
            'جناح': ('Private', 4),
            'مبني': ('Private', 4),
            'بنايه': ('Private', 4),
            'بناية': ('Private', 4),
            'بلكونة': ('Private', 4),
            'بلكونه': ('Private', 4),
            'دور': ('Private', 4),
            'ذاتي': ('Private', 4),
            'دخول': ('Private', 4),
            'وصالة': ('Private', 4),
            'نوم': ('Private', 4),
            'فاخرة': ('Private', 4),
            'بدخول': ('Private', 4),
            'وصاله': ('Private', 4),
            'خاص': ('Private', 4),
            'بتصميم': ('Private', 4),
            'غرف': ('Private', 4),
            'ملحق': ('Private', 4),
            'للعزاب': ('Private', 4),
            'أستديو': ('Private', 4),
            'أستديو': ('Private', 4),

            # OTHER (Priority 5)
            'اكواخ': ('OTHER', 5),
            'كوخ': ('OTHER', 5),
            'الكوخ': ('OTHER', 5),
            'مزرعه': ('OTHER', 5),
            'ومزرعه': ('OTHER', 5),
            'بمزرعه': ('OTHER', 5),
            'المزرعه': ('OTHER', 5),
            'مزرعة': ('OTHER', 5),
            'ومزرعة': ('OTHER', 5),
            'بمزرعة': ('OTHER', 5),
            'المزرعة': ('OTHER', 5),
            'أستراحة': ('OTHER', 5),
            'إستراحة': ('OTHER', 5),
            'أستراحه': ('OTHER', 5),
            'إستراحه': ('OTHER', 5),
            'للمناسبات': ('OTHER', 5),
            'قاعه': ('OTHER', 5),
            'قاعة': ('OTHER', 5),
            'للاحتفالات': ('OTHER', 5),
            'للافراح': ('OTHER', 5),
            'والمناسبات': ('OTHER', 5),
            'مؤتمرات': ('OTHER', 5),
            'المناسبات': ('OTHER', 5),
            'المؤتمرات': ('OTHER', 5),
            'قاعات': ('OTHER', 5),
            'مناسبات': ('OTHER', 5),
            'استراحه': ('OTHER', 5),
            'استراحات': ('OTHER', 5),
            'واستراحه': ('OTHER', 5),
            'استرحه': ('OTHER', 5),
            'استراحة': ('OTHER', 5),
            'شالية': ('OTHER', 5),
            'شاليه': ('OTHER', 5),
            'مكتب': ('OTHER', 5),
            'محل': ('OTHER', 5),
            'جمعيه': ('OTHER', 5),
            'سوق': ('OTHER', 5),
            'متجر': ('OTHER', 5),
            'مطعم': ('OTHER', 5),
            'بوفيه': ('OTHER', 5),
            'بوفية': ('OTHER', 5),
            'قهوة': ('OTHER', 5),
            'قهوه': ('OTHER', 5),
            'المستشفي': ('OTHER', 5),
            'صيدليه': ('OTHER', 5),
            'صيدلية': ('OTHER', 5),
            'للمقاولات': ('OTHER', 5),
            'مخيمات': ('OTHER', 5),
            'مخيم': ('OTHER', 5),
            'سيارات': ('OTHER', 5),
            'لا يوجد': ('OTHER', 5),
            'لا توجد': ('OTHER', 5),
            'مغلق': ('OTHER', 5),
            'لايوجد': ('OTHER', 5),
            'لاتوجد': ('OTHER', 5),
            'مغلقة': ('OTHER', 5),
            'مغلقه': ('OTHER', 5),
            'غير سياحي': ('OTHER', 5),
            'الاغلاق': ('OTHER', 5),
            'اغلاق': ('OTHER', 5),
            'لاينطبق': ('OTHER', 5),
            'غيرمتوفر': ('OTHER', 5),
            'غير متوفر': ('OTHER', 5),
            'عدم توفر': ('OTHER', 5),
            'غير متوفرة': ('OTHER', 5),
            'عدم متوفره': ('OTHER', 5),
            'آستراحه': ('OTHER', 5),
            'اسراحة': ('OTHER', 5),
            'تنظيف': ('OTHER', 5),
            'تمليك': ('OTHER', 5),
            'غسيل': ('OTHER', 5),
            'تنضيف': ('OTHER', 5),
            'ازاله': ('OTHER', 5),
            'متجر': ('OTHER', 5),
            'كلين': ('OTHER', 5),
        }

        # Combine all keywords
        self.all_keywords = {**self.keyword_priority_en, **self.keyword_priority_ar}

        # FIXED: Corrected within-sentence priority order
        self.within_sentence_priority = {
            'yearly/monthly': 1,
            'Private': 2,
            'OTHER': 3,
            'Housing Accommodation': 4,
            'DMC': 5
        }

        # FIXED: Corrected frequency tie-breaking priority order
        self.frequency_tie_breaking = ['Housing', 'Yearly/monthly', 'Private', 'Other', 'DMC']

        # ADDED: Rule 6 - Business Terms and Names
        self.arabic_names = {'محمد', 'عبدالله', 'عبدالعزيز', 'سعيد', 'حسن', 'أحمد', 'سالم', 'صالح', 'خالد', 'حسين','احمد','علي','سعد','بن','عبدالرحمن','ابراهيم','ناصر','فهد','علي','الشهراني'}
        self.english_names = {'mohammed', 'abdullah', 'ahmed', 'khalid', 'hassan', 'salim', 'saeed'}
        self.business_terms = {'شركة', 'مؤسسة', 'المحدودة', 'التجارية', 'للتجارة', 'مجموعة','العقاريه','شركه', 'مؤسسه', 'المحدوده', 'التجاريه', 'للتجاره', 'مجموعه','العقارية','للتشغيل','للخدمات'}

        # NEW: ISIC codes for Housing and DMC
        self.housing_isic_codes = {
            '551011', '551012', '551013', '551021', '551022', '551023', '551024',
            '551041', '551042', '551043', '551044', '551046', '551060', '551071',
            '551014', '551015', '551025', '552003',
        }

        self.dmc_isic_codes = {
            '791101', '791223', '799014', '799032', '551081'
        }

        # NEW: Booking type classification mappings
        self.booking_type_housing = {
            'hotels', 'motels', 'aparthotels', 'chalets', 'holiday homes', 'inns',
            'economy hotels', 'lodges', 'resorts', 'capsule hotels'
        }

        self.booking_type_private = {
            'apartments', 'bed and breakfasts', 'villas', 'homestays', 'hostels', 'guest houses'
        }

        self.booking_type_other = {
            'luxury tents', 'country houses', 'campsites', 'farm stays', 'holiday parks'
        }

        # List of common Arabic first names to prevent misclassification
        self.arabic_first_names = ["عبدالله", "محمد", "أحمد", "سعود", "نورة", "فاطمة"]

        # Keywords that force yearly/monthly classification
        self.rental_keywords = ["ايجار", "إيجار", "تأجير", "تاجير", "يومي"]

    def detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detect column names with comprehensive mapping."""
        required_columns = {
            'Final_Entity_ID': ['Final Entity ID', 'Final_Entity_ID', 'entity_id','EntityID'],
            'DATA_SOURCE': ['DATA_SOURCE', 'data_source', 'Source', 'source','SRC_NAME'],
            'LICENSE_IN_BOOKING': ['LICENSE_IN_BOOKING', 'license_in_booking', 'License_In_Booking', 'booking_license'],
            'TLG_License_Status': ['TLG_License_Status', 'tlg_license_status', 'TLG_Status', 'tlg_status'],
            'Facility_Accomodation': ['Facility_Accomodation', 'facility_accommodation', 'facility_name', 'name', 'Name', 'FACILITY_NAME'],
            'arabic_sentences': ['arabic_sentences', 'Arabic_Sentences', 'arabic_text', 'Arabic_Text', 'name_ar'],
            'english_sentences': ['english_sentences', 'English_Sentences', 'english_text', 'English_Text', 'name_en'],
            'Balady_Number': ['Balady_Number', 'balady_number', 'Balady', 'balady'],
            'CR_NUMBER': ['CR_NUMBER', 'cr_number', 'CR', 'cr'],
            'Tourism_License': ['Tourism_License', 'tourism_license', 'Tourism', 'tourism'],
            'Classification': ['Classification', 'classification', 'Class', 'class', 'Category', 'category'],
            'type': ['type', 'Type', 'TYPE', 'booking_type', 'Booking_Type'],
            'ISIC_Code': ['ISIC_Code', 'isic_code', 'ISIC', 'isic', 'Isic_Code', 'IsicCode', 'ISIC_CODE']
        }

        detected_columns = {}
        available_columns = set(df.columns)

        for standard_name, possible_names in required_columns.items():
            for possible_name in possible_names:
                if possible_name in available_columns:
                    detected_columns[standard_name] = possible_name
                    break

            # If not found, use standard name as fallback
            if standard_name not in detected_columns:
                detected_columns[standard_name] = standard_name

        return detected_columns

    def check_license_presence(self, row: pd.Series) -> bool:
        """Check if any license field contains required keywords."""
        license_fields = ['Balady_Number', 'CR_NUMBER', 'Tourism_License']

        for field in license_fields:
            if field in row and pd.notna(row[field]):
                value = str(row[field]).strip()
                if value and value.lower() not in ['nan', '', 'null', 'none']:
                    return True
        return False

    def apply_rule_1_tlg_active_license(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 1: TLG Source + Active License → Housing"""
        columns = self.detect_columns(group_df)

        # Check if required columns exist
        if columns['DATA_SOURCE'] not in group_df.columns:
            return None

        if columns['TLG_License_Status'] not in group_df.columns:
            return None

        # Check for TLG source
        tlg_rows = group_df[group_df[columns['DATA_SOURCE']] == 'TLG']

        if len(tlg_rows) == 0:
            return None

        # Check for active license status
        active_license_rows = tlg_rows[tlg_rows[columns['TLG_License_Status']].str.lower() == 'active']

        if len(active_license_rows) > 0:
            return {
                'final_classification': 'Housing',
                'detected_category': 'Rule_1_TLG_Active_Housing',
                'priority': 1,
                'matched_keywords': ['TLG', 'Active_License'],
                'unmatched_keywords': [],
                'conflict_flag': False,
                'conflicting_classifications': []
            }
        else:
            return None

    def apply_rule_1_5_momra_isic_classification(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 1.5: MOMRA + ISIC Code Classification"""
        columns = self.detect_columns(group_df)

        if columns['DATA_SOURCE'] not in group_df.columns:
            return None

        momra_rows = group_df[group_df[columns['DATA_SOURCE']].str.upper() == 'MOMRA']
        if len(momra_rows) == 0:
            return None

        if columns['ISIC_Code'] not in group_df.columns:
            return None

        classification_from_isic = None
        matched_isic_codes = []

        for idx, row in momra_rows.iterrows():
            if columns['ISIC_Code'] in row:
                raw_value = row[columns['ISIC_Code']]

                if pd.notna(raw_value):
                    # Handle both float and string ISIC codes
                    if isinstance(raw_value, (int, float)):
                        isic_code = str(int(raw_value))
                    else:
                        isic_code = str(raw_value).strip()

                    if isic_code in self.housing_isic_codes:
                        classification_from_isic = 'Housing'
                        matched_isic_codes.append(isic_code)
                        break
                    elif isic_code in self.dmc_isic_codes:
                        classification_from_isic = 'DMC'
                        matched_isic_codes.append(isic_code)
                        break

        if classification_from_isic is None:
            return None

        return {
            'final_classification': classification_from_isic,
            'detected_category': f'Rule_1_5_MOMRA_ISIC_{classification_from_isic}',
            'priority': 1.5,
            'matched_keywords': matched_isic_codes + ['MOMRA'],
            'unmatched_keywords': [],
            'conflict_flag': False,
            'conflicting_classifications': []
        }

    def rule_2_step_1_exact_keyword_matching(self, text: str) -> Tuple[Optional[str], List[str], bool]:
        """Rule 2 Step 1: EXACT keyword matching with corrected priority logic."""
        if text is None:
            return None, [], False

        text_str = str(text).strip()
        if not text_str or text_str.lower() in {'nan', 'null', 'none'}:
            return None, [], False

        matched_keywords: List[str] = []
        found_classifications: List[str] = []

        arabic_boundary = r"[\s,.;:!؟،\-_'\"\(\)\[\]\{\}\/\\]"

        def has_english_token(keyword: str, s: str) -> bool:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            return re.search(pattern, s, flags=re.IGNORECASE) is not None

        def has_arabic_token(keyword: str, s: str) -> bool:
            pattern = r'(^|' + arabic_boundary + r')' + re.escape(keyword) + r'($|' + arabic_boundary + r')'
            return re.search(pattern, s) is not None

        def contains_token(keyword: str, s: str) -> bool:
            return has_english_token(keyword, s) if re.search(r'[A-Za-z]', keyword) else has_arabic_token(keyword, s)

        def add_match(keyword: str, classification: str) -> None:
            if keyword not in matched_keywords:
                matched_keywords.append(keyword)
            found_classifications.append(classification)

        # Rental keywords: collect but do not early-return
        for keyword in getattr(self, 'rental_keywords', []):
            if contains_token(keyword, text_str):
                if keyword == 'ايجار' and contains_token('شهري', text_str):
                    add_match('ايجار', 'Yearly/monthly')
                    add_match('شهري', 'Yearly/monthly')
                else:
                    add_match(keyword, 'Yearly/monthly')

        # English exact tokens
        for keyword, (classification, _) in self.keyword_priority_en.items():
            if has_english_token(keyword, text_str):
                add_match(keyword, classification)

        # Arabic exact tokens with 'الشهري' name handling
        for keyword, (classification, _) in self.keyword_priority_ar.items():
            if keyword == 'الشهري':
                if any((f"{name} الشهري") in text_str for name in getattr(self, 'arabic_first_names', [])):
                    continue
            if has_arabic_token(keyword, text_str):
                add_match(keyword, classification)

        if not matched_keywords:
            return None, [], False

        # Canonicalize labels
        canonical_map = {
            'Housing Accommodation': 'Housing',
            'yearly/monthly': 'Yearly/monthly',
            'OTHER': 'Other',
        }
        canonical_classes = [canonical_map.get(c, c) for c in found_classifications]
        unique_classes = list(dict.fromkeys(canonical_classes))

        if len(unique_classes) == 1:
            return unique_classes[0], matched_keywords, False

        # Corrected priority
        priority_map = {
            'Yearly/monthly': 1,
            'Private': 2,
            'Other': 3,
            'Housing': 4,
            'DMC': 5,
        }
        best_cls = None
        best_pr = 999
        for cls in unique_classes:
            pr = priority_map.get(cls, 999)
            if pr < best_pr:
                best_pr = pr
                best_cls = cls

        return best_cls, matched_keywords, True

    def rule_2_step_1_classify_all_records(self, group_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Rule 2 Step 1: Classify each record using EXACT keyword matching with corrected priority."""
        columns = self.detect_columns(group_df)
        record_results = []

        for idx, row in group_df.iterrows():
            # Collect text from all available text columns
            text_columns = [
                columns['arabic_sentences'], columns['english_sentences'],
                columns['Facility_Accomodation']
            ]

            all_text = []
            for col in text_columns:
                if col in row and pd.notna(row[col]):
                    text_value = str(row[col]).strip()
                    if text_value and text_value.lower() not in ['nan', 'null', 'none', '']:
                        all_text.append(text_value)

            combined_text = ' '.join(all_text)

            if combined_text.strip():
                classification, matched_keywords, has_conflict = self.rule_2_step_1_exact_keyword_matching(combined_text)

                record_result = {
                    'row_index': idx,
                    'text': combined_text[:100] + '...' if len(combined_text) > 100 else combined_text,
                    'classification': classification,
                    'matched_keywords': matched_keywords,
                    'has_sentence_conflict': has_conflict
                }
            else:
                record_result = {
                    'row_index': idx,
                    'text': '',
                    'classification': None,
                    'matched_keywords': [],
                    'has_sentence_conflict': False
                }

            record_results.append(record_result)

        return record_results

    def rule_2_step_2_license_housing_check(self, group_df: pd.DataFrame, step_1_classifications: List[str]) -> Dict[str, Any]:
        """Rule 2 Step 2: License+Housing combinations check."""
        # Check if license columns exist
        license_fields = ['Balady_Number', 'CR_NUMBER', 'Tourism_License']
        has_license_columns = any(field in group_df.columns for field in license_fields)

        if not has_license_columns:
            return None

        has_license = group_df.apply(self.check_license_presence, axis=1).any()

        if has_license:
            # Check if any Step 1 classification is Housing
            if 'Housing' in step_1_classifications:
                return {
                    'final_classification': 'Housing',
                    'detected_category': 'Rule_2_Step_2_License_Housing',
                    'priority': 2,
                    'matched_keywords': ['License', 'Housing_from_step1'],
                    'unmatched_keywords': [],
                    'conflict_flag': False,
                    'conflicting_classifications': []
                }

        return None

    def rule_2_step_3_entity_frequency_analysis(self, record_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Rule 2 Step 3: Entity-level frequency analysis with corrected logic."""
        # Get all valid classifications from Step 1
        valid_classifications = []
        all_matched_keywords = []
        sentence_conflicts_detected = False

        for result in record_results:
            if result['classification']:
                valid_classifications.append(result['classification'])
                all_matched_keywords.extend(result['matched_keywords'])

                if result['has_sentence_conflict']:
                    sentence_conflicts_detected = True

        if not valid_classifications:
            return None

        # Count frequency
        freq_counter = Counter(valid_classifications)
        max_freq = max(freq_counter.values())
        most_frequent = [cls for cls, freq in freq_counter.items() if freq == max_freq]

        if len(most_frequent) == 1:
            # No frequency conflict
            final_classification = most_frequent[0]
            frequency_conflict = False
        else:
            # Frequency tie - use CORRECTED tie-breaking priority
            final_classification = None
            for priority_cls in self.frequency_tie_breaking:
                if priority_cls in most_frequent:
                    final_classification = priority_cls
                    break

            if final_classification is None:
                final_classification = most_frequent[0]

            frequency_conflict = True

        return {
            'final_classification': final_classification,
            'detected_category': 'Rule_2_Step_3_Frequency',
            'priority': 2,
            'matched_keywords': list(set(all_matched_keywords)),
            'unmatched_keywords': [],
            'conflict_flag': sentence_conflicts_detected or frequency_conflict,
            'conflicting_classifications': most_frequent if frequency_conflict else [],
            'frequency_details': dict(freq_counter)
        }

    def apply_rule_2_exact_keyword_classification(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 2: EXACT Keyword-Based Classification (Step 1→2→3) with corrected logic."""
        # Step 1: EXACT keyword matching
        record_results = self.rule_2_step_1_classify_all_records(group_df)

        # Get Step 1 classifications for Step 2
        step_1_classifications = []
        for result in record_results:
            if result['classification']:
                step_1_classifications.append(result['classification'])

        if not step_1_classifications:
            return None

        # Step 2: License+Housing combinations check
        step_2_result = self.rule_2_step_2_license_housing_check(group_df, step_1_classifications)
        if step_2_result:
            return step_2_result

        # Step 3: Entity-level frequency analysis
        step_3_result = self.rule_2_step_3_entity_frequency_analysis(record_results)
        if step_3_result:
            return step_3_result

        return None

    def apply_rule_3_existing_classification_frequency(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 3: Existing Classification Column Frequency Analysis"""
        columns = self.detect_columns(group_df)

        # Check if Classification column exists
        if columns['Classification'] not in group_df.columns:
            return None

        classifications = group_df[columns['Classification']].dropna()

        # Filter out empty/null values and 'Unclassified'
        valid_classifications = []
        for cls in classifications:
            cls_str = str(cls).strip()
            if cls_str and cls_str.lower() not in ['nan', 'null', 'none', 'unclassified', '']:
                valid_classifications.append(cls_str)

        if len(valid_classifications) == 0:
            return None

        freq_counter = Counter(valid_classifications)
        max_freq = max(freq_counter.values())
        most_frequent = [cls for cls, freq in freq_counter.items() if freq == max_freq]

        if len(most_frequent) == 1:
            final_classification = most_frequent[0]
            conflict_flag = False
            conflicting_classifications = []
        else:
            # Handle conflicts using tie-breaking
            final_classification = None
            for priority_cls in self.frequency_tie_breaking:
                if priority_cls in most_frequent:
                    final_classification = priority_cls
                    break

            if final_classification is None:
                final_classification = most_frequent[0]

            conflict_flag = True
            conflicting_classifications = most_frequent

        return {
            'final_classification': final_classification,
            'detected_category': 'Rule_3_Existing_Classification_Frequency',
            'priority': 3,
            'matched_keywords': [f'existing_{cls}_{freq}' for cls, freq in freq_counter.items()],
            'unmatched_keywords': [],
            'conflict_flag': conflict_flag,
            'conflicting_classifications': conflicting_classifications
        }

    def apply_rule_4_booking_license_patterns(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """UPDATED Rule 4: Booking Source + Type/License Number Patterns → Private/Housing/Other"""
        columns = self.detect_columns(group_df)

        # Check if required columns exist
        if columns['DATA_SOURCE'] not in group_df.columns:
            return None

        # Check for Booking source
        booking_rows = group_df[group_df[columns['DATA_SOURCE']] == 'Booking']

        if len(booking_rows) == 0:
            return None

        # Check each booking row
        for _, row in booking_rows.iterrows():
            # STEP 1: Check 'type' column first and classify based on categories
            if columns['type'] in row and pd.notna(row[columns['type']]):
                type_value = str(row[columns['type']]).strip().lower()
                if type_value and type_value.lower() not in ['nan', 'null', 'none', '']:
                    # Check if type belongs to Housing category
                    if type_value in self.booking_type_housing:
                        return {
                            'final_classification': 'Housing',
                            'detected_category': 'Rule_4_Booking_Type_Housing',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'Type_{type_value}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }

                    # Check if type belongs to Private category
                    elif type_value in self.booking_type_private:
                        return {
                            'final_classification': 'Private',
                            'detected_category': 'Rule_4_Booking_Type_Private',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'Type_{type_value}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }

                    # Check if type belongs to Other category
                    elif type_value in self.booking_type_other:
                        return {
                            'final_classification': 'Other',
                            'detected_category': 'Rule_4_Booking_Type_Other',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'Type_{type_value}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }

            # STEP 2: If type is null/missing or not in categories, check license numbers
            if columns['LICENSE_IN_BOOKING'] in row and pd.notna(row[columns['LICENSE_IN_BOOKING']]):
                license_number = str(row[columns['LICENSE_IN_BOOKING']]).strip()

                if license_number and license_number.lower() not in ['nan', 'null', 'none', '']:
                    # NEW: License starting with '7' → Other
                    if license_number.startswith('7'):
                        return {
                            'final_classification': 'Other',
                            'detected_category': 'Rule_4_Booking_License_7',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'License_{license_number}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }
                    # License starting with '5' → Private
                    elif license_number.startswith('5'):
                        return {
                            'final_classification': 'Private',
                            'detected_category': 'Rule_4_Booking_License_5',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'License_{license_number}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }
                    # License starting with '1' → Housing
                    elif license_number.startswith('1'):
                        return {
                            'final_classification': 'Housing',
                            'detected_category': 'Rule_4_Booking_License_1',
                            'priority': 4,
                            'matched_keywords': ['Booking', f'License_{license_number}'],
                            'unmatched_keywords': [],
                            'conflict_flag': False,
                            'conflicting_classifications': []
                        }

        return None

    def apply_rule_5_fallback(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 5: Fallback Rule"""
        columns = self.detect_columns(group_df)

        # Check if Classification column exists
        if columns['Classification'] not in group_df.columns:
            return None

        classifications = group_df[columns['Classification']].dropna().unique()

        # Filter out empty/null values and 'Unclassified'
        valid_classifications = []
        for cls in classifications:
            cls_str = str(cls).strip()
            if cls_str and cls_str.lower() not in ['nan', 'null', 'none', 'unclassified', '']:
                valid_classifications.append(cls)

        if len(valid_classifications) == 0:
            return None

        # Apply tie-breaking priority
        final_classification = None
        for priority_cls in self.frequency_tie_breaking:
            if priority_cls in valid_classifications:
                final_classification = priority_cls
                break

        if final_classification is None:
            final_classification = valid_classifications[0]

        return {
            'final_classification': final_classification,
            'detected_category': 'Rule_5_Fallback_Housing',
            'priority': 5,
            'matched_keywords': list(valid_classifications),
            'unmatched_keywords': [],
            'conflict_flag': len(valid_classifications) > 1,
            'conflicting_classifications': list(valid_classifications) if len(valid_classifications) > 1 else []
        }

    def apply_rule_6_business_terms_momra(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 6: Business Terms/Names + MOMRA → Housing"""
        columns = self.detect_columns(group_df)

        # Check if DATA_SOURCE column exists
        if columns['DATA_SOURCE'] not in group_df.columns:
            return None

        # Check for MOMRA source
        momra_rows = group_df[group_df[columns['DATA_SOURCE']] == 'MOMRA']

        if len(momra_rows) == 0:
            return None

        # Collect text from all available text columns for MOMRA rows
        found_business_terms = []
        found_names = []

        for idx, row in momra_rows.iterrows():
            text_columns = [
                columns['arabic_sentences'], columns['english_sentences'],
                columns['Facility_Accomodation']
            ]

            all_text = []
            for col in text_columns:
                if col in row and pd.notna(row[col]):
                    text_value = str(row[col]).strip()
                    if text_value and text_value.lower() not in ['nan', 'null', 'none', '']:
                        all_text.append(text_value)

            combined_text = ' '.join(all_text)

            if combined_text.strip():
                # Check for business terms
                for term in self.business_terms:
                    if term in combined_text:
                        found_business_terms.append(term)

                # Check for Arabic names
                for name in self.arabic_names:
                    if name in combined_text:
                        found_names.append(name)

                # Check for English names (case insensitive)
                combined_text_lower = combined_text.lower()
                for name in self.english_names:
                    if name.lower() in combined_text_lower:
                        found_names.append(name)

        # If any business terms or names found in MOMRA data → Housing
        if found_business_terms or found_names:
            all_found_terms = found_business_terms + found_names

            return {
                'final_classification': 'Housing',
                'detected_category': 'Rule_6_Business_Terms_MOMRA',
                'priority': 6,
                'matched_keywords': all_found_terms,
                'unmatched_keywords': [],
                'conflict_flag': False,
                'conflicting_classifications': []
            }
        else:
            return None

    def apply_rule_7_substring_matching(self, group_df: pd.DataFrame) -> Dict[str, Any]:
        """Rule 7: Substring Matching (>3 chars) → Final Fallback"""
        columns = self.detect_columns(group_df)

        # Collect all text from all records
        all_text_data = []

        for idx, row in group_df.iterrows():
            text_columns = [
                columns['arabic_sentences'], columns['english_sentences'],
                columns['Facility_Accomodation']
            ]

            all_text = []
            for col in text_columns:
                if col in row and pd.notna(row[col]):
                    text_value = str(row[col]).strip()
                    if text_value and text_value.lower() not in ['nan', 'null', 'none', '']:
                        all_text.append(text_value)

            combined_text = ' '.join(all_text)
            if combined_text.strip():
                all_text_data.append({
                    'row_index': idx,
                    'text': combined_text,
                    'classifications': [],
                    'matched_keywords': []
                })

        if not all_text_data:
            return None

        # Apply substring matching with >3 character filter
        for text_data in all_text_data:
            text = text_data['text']

            # Check English keywords (>3 chars only)
            for keyword, (classification, priority) in self.keyword_priority_en.items():
                if len(keyword) > 3:
                    if keyword.lower() in text.lower():
                        text_data['classifications'].append(classification)
                        text_data['matched_keywords'].append(keyword)

            # Check Arabic keywords (>3 chars only)
            for keyword, (classification, priority) in self.keyword_priority_ar.items():
                if len(keyword) > 3:
                    if keyword in text:
                        text_data['classifications'].append(classification)
                        text_data['matched_keywords'].append(keyword)

        # Collect all classifications from substring matching
        all_classifications = []
        all_matched_keywords = []

        for text_data in all_text_data:
            all_classifications.extend(text_data['classifications'])
            all_matched_keywords.extend(text_data['matched_keywords'])

        if not all_classifications:
            return None

        # Apply frequency analysis
        freq_counter = Counter(all_classifications)
        max_freq = max(freq_counter.values())
        most_frequent = [cls for cls, freq in freq_counter.items() if freq == max_freq]

        if len(most_frequent) == 1:
            final_classification = most_frequent[0]
            frequency_conflict = False
        else:
            # Apply tie-breaking priority
            final_classification = None
            for priority_cls in self.frequency_tie_breaking:
                if priority_cls in most_frequent:
                    final_classification = priority_cls
                    break

            if final_classification is None:
                final_classification = most_frequent[0]

            frequency_conflict = True

        # Map to standard format
        if final_classification == 'Housing Accommodation':
            final_classification = 'Housing'
        elif final_classification == 'yearly/monthly':
            final_classification = 'Yearly/monthly'
        elif final_classification == 'OTHER':
            final_classification = 'Other'

        return {
            'final_classification': final_classification,
            'detected_category': 'Rule_7_Substring_Matching',
            'priority': 7,
            'matched_keywords': list(set(all_matched_keywords)),
            'unmatched_keywords': [],
            'conflict_flag': frequency_conflict,
            'conflicting_classifications': most_frequent if frequency_conflict else [],
            'frequency_details': dict(freq_counter)
        }

    def classify_group(self, group_df: pd.DataFrame, entity_id: Any) -> Dict[str, Any]:
        """Apply classification process with ALL RULES including NEW MOMRA/ISIC rules."""
        try:
            # Rule 1: TLG + Active License → Housing
            result = self.apply_rule_1_tlg_active_license(group_df)
            if result:
                return result

            # NEW Rule 1.5: MOMRA + ISIC Code Classification
            result = self.apply_rule_1_5_momra_isic_classification(group_df)
            if result:
                return result

            # Rule 2: EXACT Keyword-Based Classification (Step 1→2→3)
            result = self.apply_rule_2_exact_keyword_classification(group_df)
            if result:
                return result

            # Rule 3: Existing Classification Frequency Analysis
            result = self.apply_rule_3_existing_classification_frequency(group_df)
            if result:
                return result

            # UPDATED Rule 4: Booking + Type/License Patterns → Private/Housing/Other
            result = self.apply_rule_4_booking_license_patterns(group_df)
            if result:
                return result

            # Rule 5: Fallback Rule
            result = self.apply_rule_5_fallback(group_df)
            if result:
                return result

            # Rule 6: Business Terms/Names + MOMRA → Housing
            result = self.apply_rule_6_business_terms_momra(group_df)
            if result:
                return result

            # Rule 7: Substring Matching (>3 chars) → Final Fallback
            result = self.apply_rule_7_substring_matching(group_df)
            if result:
                return result

            # If all rules fail → Unclassified
            return {
                'final_classification': 'Unclassified',
                'detected_category': 'All_Rules_Failed',
                'priority': 999,
                'matched_keywords': [],
                'unmatched_keywords': [],
                'conflict_flag': False,
                'conflicting_classifications': []
            }

        except Exception as e:
            return {
                'final_classification': 'Processing_Error',
                'detected_category': 'Processing_Error',
                'priority': 999,
                'matched_keywords': [],
                'unmatched_keywords': [],
                'conflict_flag': True,
                'conflicting_classifications': [],
                'error_message': str(e)
            }

    def classify_dataset(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Classify entire dataset with ALL RULES including NEW MOMRA/ISIC rules."""
        # Detect and map columns
        columns = self.detect_columns(df)
        entity_id_column = columns['Final_Entity_ID']

        print(f"Processing {len(df)} rows for {df[entity_id_column].nunique()} unique entities...")

        # Clean and normalize DATA_SOURCE values
        if columns['DATA_SOURCE'] in df.columns:
            df[columns['DATA_SOURCE']] = df[columns['DATA_SOURCE']].astype(str).str.strip()

        # Group by entity
        grouped = df.groupby(entity_id_column)
        total_entities = len(grouped)

        # Process each entity group
        entity_classification_map = {}
        processed = 0

        for entity_id, group_df in grouped:
            classification_result = self.classify_group(group_df, entity_id)
            entity_classification_map[entity_id] = classification_result

            processed += 1
            if processed % 1000 == 0:
                print(f"   Processed {processed}/{total_entities} entities...")

        # Create results dataframe
        results_data = []
        for entity_id, result in entity_classification_map.items():
            result['entity_id'] = entity_id
            results_data.append(result)

        unique_results_df = pd.DataFrame(results_data)

        # Ensure all required columns are present
        required_columns = [
            'entity_id', 'matched_keywords', 'detected_category', 'priority',
            'unmatched_keywords', 'final_classification', 'conflict_flag',
            'conflicting_classifications'
        ]

        for col in required_columns:
            if col not in unique_results_df.columns:
                unique_results_df[col] = None

        # Add classification columns to original dataframe
        df_with_classification = df.copy()

        # Add new classification columns
        df_with_classification['matched_keywords'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('matched_keywords', [])
        )
        df_with_classification['detected_category'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('detected_category', '')
        )
        df_with_classification['priority'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('priority', 999)
        )
        df_with_classification['unmatched_keywords'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('unmatched_keywords', [])
        )
        df_with_classification['final_classification'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('final_classification', 'Unclassified')
        )
        df_with_classification['conflict_flag'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('conflict_flag', False)
        )
        df_with_classification['conflicting_classifications'] = df_with_classification[entity_id_column].map(
            lambda x: entity_classification_map.get(x, {}).get('conflicting_classifications', [])
        )

        # Print summary statistics
        print(f"\nClassification Summary:")
        print(f"   Total entities: {len(unique_results_df)}")
        print(f"   Total rows: {len(df_with_classification)}")

        # Classification distribution
        classification_counts = unique_results_df['final_classification'].value_counts()
        print(f"\nClassification Distribution:")
        for classification, count in classification_counts.items():
            percentage = (count / len(unique_results_df)) * 100
            print(f"   {classification}: {count} ({percentage:.1f}%)")

        # Rule distribution
        rule_counts = unique_results_df['detected_category'].value_counts()
        print(f"\nRule Distribution:")
        for rule, count in rule_counts.items():
            percentage = (count / len(unique_results_df)) * 100
            print(f"   {rule}: {count} ({percentage:.1f}%)")

        print(f"\nClassification completed successfully!")

        return df_with_classification, unique_results_df


def _self_test_run():
    data = {
        'Final Entity ID': [1, 1, 2, 3],
        'DATA_SOURCE': ['TLG', 'Other', 'MOMRA', 'Booking'],
        'TLG_License_Status': ['Active', None, None, None],
        'Arabic_Sentences': ['اعلان ايجار شهري', 'محمد الشهري متاح', 'للشقق المخدومة', 'نوع hotels'],
        'English_Sentences': ['Hotel Apartments', None, None, None],
        'Facility_Accomodation': ['Test Hotel', None, None, None],
        'ISIC_Code': [None, None, '551011', None],
        'LICENSE_IN_BOOKING': [None, None, None, '512345'],
        'Classification': [None, None, None, None],
        'type': [None, None, None, 'hotels'],
    }
    df = pd.DataFrame(data)
    classifier = ExactMatchAccommodationClassifier()
    classified_df, summary_df = classifier.classify_dataset(df)
    print("\nSelf-test results (head):")
    print(classified_df.head().to_string(index=False))
    print(summary_df.head().to_string(index=False))

# --- CLI helpers and main ---

def get_user_input():
    print("=" * 60)
    print("ACCOMMODATION CLASSIFICATION SYSTEM")
    print("=" * 60)
    print()
    while True:
        file_path = input("Enter the path to your Excel file: ").strip()
        if not file_path:
            print("Please enter a file path.")
            continue
        file_path = file_path.strip('"').strip("'")
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            print("Please check the path and try again.")
            continue
        if not file_path.lower().endswith(('.xlsx', '.xls')):
            print("Please provide an Excel file (.xlsx or .xls)")
            continue
        return file_path


def get_sheet_name(file_path):
    try:
        excel_file = pd.ExcelFile(file_path)
        sheet_names = excel_file.sheet_names
        print(f"\nAvailable sheets in the Excel file:")
        for i, sheet in enumerate(sheet_names, 1):
            print(f"   {i}. {sheet}")
        print(f"\nPress Enter to use the first sheet: '{sheet_names[0]}'")
        sheet_input = input("Or enter sheet name/number: ").strip()
        if not sheet_input:
            return sheet_names[0]
        try:
            sheet_num = int(sheet_input)
            if 1 <= sheet_num <= len(sheet_names):
                return sheet_names[sheet_num - 1]
            else:
                print(f"Invalid sheet number. Using first sheet: '{sheet_names[0]}'")
                return sheet_names[0]
        except ValueError:
            if sheet_input in sheet_names:
                return sheet_input
            else:
                print(f"Sheet '{sheet_input}' not found. Using first sheet: '{sheet_names[0]}'")
                return sheet_names[0]
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None


def get_output_path(input_path):
    base_name = os.path.splitext(input_path)[0]
    return f"{base_name}_classified.xlsx"


def main():
    try:
        if len(sys.argv) > 1:
            input_file = sys.argv[1]

            sheet_name = get_sheet_name(input_file)
            if sheet_name is None:
                return

            output_file = get_output_path(input_file)
            print(f"\nReading data from: {input_file}")
            print(f"Sheet: {sheet_name}")
            print(f"Output will be saved to: {output_file}")

            df = pd.read_excel(input_file, sheet_name=sheet_name)
            print(f"Loaded {len(df)} rows and {len(df.columns)} columns")

            classifier = ExactMatchAccommodationClassifier()
            columns = classifier.detect_columns(df)
            entity_id_column = columns['Final_Entity_ID']
            if entity_id_column not in df.columns:
                print("Error: Required entity ID column not found in the data")
                print("Looking for one of: [Final Entity ID, Final_Entity_ID, entity_id, EntityID]")
                print(f"Available columns: {list(df.columns)}")
                return

            classified_df, summary_df = classifier.classify_dataset(df)
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                classified_df.to_excel(writer, sheet_name='Classified_Data', index=False)
                summary_df.to_excel(writer, sheet_name='Classification_Summary', index=False)

            print(f"\nResults saved successfully to: {output_file}")
        else:
            _self_test_run()
    except FileNotFoundError:
        print("Error: The file was not found at the specified path.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()