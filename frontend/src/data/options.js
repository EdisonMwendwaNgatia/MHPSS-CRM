const list = (values, blank = "Select") => values.map((v) => ({ label: v || blank, value: v }))

export const GENDERS = list(["", "Male", "Female", "Other"])
export const KENYA_COUNTIES = list([
	"", "Baringo", "Bomet", "Bungoma", "Busia", "Elgeyo-Marakwet", "Embu", "Garissa", "Homa Bay",
	"Isiolo", "Kajiado", "Kakamega", "Kericho", "Kiambu", "Kilifi", "Kirinyaga", "Kisii", "Kisumu",
	"Kitui", "Kwale", "Laikipia", "Lamu", "Machakos", "Makueni", "Mandera", "Marsabit", "Meru",
	"Migori", "Mombasa", "Murang'a", "Nairobi", "Nakuru", "Nandi", "Narok", "Nyamira", "Nyandarua",
	"Nyeri", "Samburu", "Siaya", "Taita-Taveta", "Tana River", "Tharaka-Nithi", "Trans Nzoia",
	"Turkana", "Uasin Gishu", "Vihiga", "Wajir", "West Pokot",
])
export const DISABILITY_TYPES = list([
	"", "Visual impairment / Blindness", "Hearing impairment / Deafness", "Intellectual disability",
	"Physical disability / Mobility impairment", "Other",
])
export const STREAMS = list(["", "Scholarship/Education", "Enterprise Development", "Workforce Development"])
export const REFERRALS = list(["", "School", "Peer", "Self", "Other"])
export const SESSION_TYPES = list(["First Session", "Follow-Up", "Termination"])
export const MODES = list(["", "Physical Individual", "Physical Group", "Tele-counselling", "Phone Call", "School Campaign"])
export const PHYSICAL_MODES = ["Physical Individual", "Physical Group", "School Campaign"]
export const STRESS = list(["", "Never", "Sometimes", "Always"])
export const SUPPORT = list(["", "Yes", "No", "Partial", "Not sure"])
export const COPING = list(["", "Bad", "Fair", "Good", "Very good", "Excellent"])
export const COPING_BEHAVIOURS = ["Pray/spiritual practice", "Talk to friend or family", "Keep it to myself"].map((value) => ({ label: value, value }))
export const SUPPORT_TYPES = list(["", "Individual counselling", "Group session", "Stress management", "Peer support", "Referral services", "Psychoeducation"])
export const MARITAL = list(["", "Single", "Married", "Separated", "Divorced", "Widowed", "Other"])
export const EXPOSURE = list(["", "Yes", "No", "Prefer not to say"])
export const RATINGS = list(["", "Bad", "Fair", "Good", "Very good", "Excellent"])
