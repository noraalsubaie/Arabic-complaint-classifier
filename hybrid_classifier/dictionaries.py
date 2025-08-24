from typing import Dict, List

# Category keys
HOUSING = "Housing Accommodation"
YEARLY_MONTHLY = "Yearly/Monthly"
DMC = "DMC – Destination Management Company"
PRIVATE = "Private"
OTHER = "Other"

CATEGORY_PRIORITY: Dict[str, int] = {
	HOUSING: 1,
	YEARLY_MONTHLY: 2,
	DMC: 3,
	PRIVATE: 4,
	OTHER: 5,
}

# English keywords per category
KEYWORDS_EN: Dict[str, List[str]] = {
	HOUSING: [
		"hotel", "hotels", "resort", "resorts", "residence", "residences", "suite", "suites",
		"serviced apartment", "serviced apartments", "apartment hotel", "aparthotel", "apart-hotel",
		"holiday home", "holiday homes", "chalet", "chalets", "inn", "heritage hotel", "furnished",
		"villa", "villas", "compound", "hospitality",
	],
	YEARLY_MONTHLY: [
		"monthly", "annually", "yearly", "monthly and annually", "per month", "per year",
	],
	DMC: [
		"agency", "travel", "tourism", "tour", "tours", "destination management", "dmc",
		"tourism trips organization", "specialized tourism guide", "hospitality facility consulting",
	],
	PRIVATE: [
		"private", "villa", "room", "bedroom", "studio", "rest house", "conference hall", "unit",
		"kitchen", "pool", "annex",
	],
	OTHER: [
		"farm", "palace", "office", "shop", "market", "restaurant", "buffet", "cafe",
		"hospital", "pharmacy", "camp", "closed", "non-tourism", "cleaning",
	],
}

# Arabic keywords per category (normalized expected)
KEYWORDS_AR: Dict[str, List[str]] = {
	HOUSING: [
		"فندق", "فنادق", "شقق فندقيه", "الشقق المخدومه", "بيوت العطلات", "الشاليهات", "شاليه",
		"نزل", "الشقق الفندقيه", "منتجعات", "المنتجعات", "الفنادق التراثيه", "تراثيه",
		"شقق", "مفروشه", "مساكن", "فلل", "اجنحه", "الوحدات", "منتجع", "اقامه",
	],
	YEARLY_MONTHLY: [
		"شهري", "سنوي", "شهريه", "سنه", "شهر", "شهري وسنوي", "الشهريه والسنويه",
	],
	DMC: [
		"للسفر والسياحه", "وكاله سفر وسياحه", "تنظيم الرحلات السياحيه", "ارشاد سياحي متخصص",
		"استشارات السفر والسياحه", "سياحه وسفر", "وكاله", "وكاله سياحيه", "سياحه", "سفر",
	],
	PRIVATE: [
		"فيلا", "فله", "شقه", "غرفه", "عماره", "استديو", "جناح", "بلكونه", "خاص", "غرف",
		"ملحق", "للعزاب", "ملاحق", "ملحق عائلي",
	],
	OTHER: [
		"مزرعه", "استراحه", "قاعه", "قاعة", "مؤتمرات", "مطعم", "قهوه", "صيدليه", "مخيم",
		"مغلق", "غير سياحي", "تنظيف", "مكتب", "سوق", "قصر",
	],
}