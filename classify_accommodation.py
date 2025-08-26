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
        if not text_str or text_str.lower() in ['nan', 'null', 'none']:
            return None, [], False

        # Find EXACT matching keywords only
        matched_keywords: List[str] = []
        found_classifications: List[str] = []

        # Rental keywords get added as 'Yearly/monthly' but do not early-return
        for keyword in getattr(self, 'rental_keywords', []):
            if keyword and keyword in text_str:
                if keyword == 'ايجار' and 'شهري' in text_str:
                    if 'ايجار' not in matched_keywords:
                        matched_keywords.append('ايجار')
                        found_classifications.append('Yearly/monthly')
                    if 'شهري' not in matched_keywords:
                        matched_keywords.append('شهري')
                        found_classifications.append('Yearly/monthly')
                else:
                    if keyword not in matched_keywords:
                        matched_keywords.append(keyword)
                    found_classifications.append('Yearly/monthly')

        # EXACT matching for English keywords with word boundaries
        for keyword, (classification, priority) in self.keyword_priority_en.items():
            escaped_keyword = re.escape(keyword)
            pattern = r'\b' + escaped_keyword + r'\b'
            if re.search(pattern, text_str, re.IGNORECASE):
                matched_keywords.append(keyword)
                found_classifications.append(classification)

        # EXACT matching for Arabic keywords (approximate boundaries)
        for keyword, (classification, priority) in self.keyword_priority_ar.items():
            # Special handling for "الشهري" (Arabic last name)
            if keyword == "الشهري":
                is_name = False
                for name in self.arabic_first_names:
                    if f"{name} الشهري" in text_str:
                        is_name = True
                        break
                if is_name:
                    continue

            pattern = r'(^|[\s,.;:!؟،\-_\