from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models import Trip, Stop
from datetime import datetime

api = Blueprint('api', __name__, url_prefix='/api')

# ────────────────────────────────────
# CITY DATA  (Indian + Global)
# ────────────────────────────────────

CITIES = {
    "Mumbai": {
        "country": "India", "emoji": "🇮🇳",
        "description": "City of dreams — Bollywood, colonial architecture and coastal energy.",
        "image": "https://images.unsplash.com/photo-1529253355930-ddbe423a2ac7?w=800&q=80",
        "activities": [
            {"name": "Gateway of India", "type": "Landmark", "image": "https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=400&q=80"},
            {"name": "Bollywood Studio Tour", "type": "Entertainment", "image": "https://images.unsplash.com/photo-1594909122845-11baa439b7bf?w=400&q=80"},
            {"name": "Street Food at Juhu Beach", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
            {"name": "Elephanta Caves", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=400&q=80"},
            {"name": "Marine Drive Sunset Walk", "type": "Nature", "image": "https://images.unsplash.com/photo-1570168007204-dfb528c6958f?w=400&q=80"},
            {"name": "Dharavi Slum Tour", "type": "Cultural", "image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80"},
        ]
    },
    "Delhi": {
        "country": "India", "emoji": "🇮🇳",
        "description": "India capital blending Mughal grandeur with modern hustle.",
        "image": "https://images.unsplash.com/photo-1587474260584-136574528ed5?w=800&q=80",
        "activities": [
            {"name": "Red Fort", "type": "Heritage", "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=400&q=80"},
            {"name": "Qutub Minar", "type": "Heritage", "image": "https://images.unsplash.com/photo-1548013146-72479768bada?w=400&q=80"},
            {"name": "Chandni Chowk Markets", "type": "Shopping", "image": "https://images.unsplash.com/photo-1586190848861-99aa4a171e90?w=400&q=80"},
            {"name": "India Gate", "type": "Landmark", "image": "https://images.unsplash.com/photo-1587474260584-136574528ed5?w=400&q=80"},
            {"name": "Humayun Tomb", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=400&q=80"},
            {"name": "Lotus Temple", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1558431382-27e303142255?w=400&q=80"},
        ]
    },
    "Jaipur": {
        "country": "India", "emoji": "🇮🇳",
        "description": "The Pink City — royal palaces, forts and vibrant bazaars.",
        "image": "https://images.unsplash.com/photo-1599661046289-e31897846e41?w=800&q=80",
        "activities": [
            {"name": "Amber Fort", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524230572899-a752b3835840?w=400&q=80"},
            {"name": "Hawa Mahal", "type": "Landmark", "image": "https://images.unsplash.com/photo-1477587458883-47145ed94245?w=400&q=80"},
            {"name": "City Palace", "type": "Heritage", "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&q=80"},
            {"name": "Camel Safari", "type": "Adventure", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
            {"name": "Johari Bazaar Shopping", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
            {"name": "Jantar Mantar Observatory", "type": "Heritage", "image": "https://images.unsplash.com/photo-1548013146-72479768bada?w=400&q=80"},
        ]
    },
    "Goa": {
        "country": "India", "emoji": "🇮🇳",
        "description": "India beach paradise — sun, sand, spice and Portuguese history.",
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=800&q=80",
        "activities": [
            {"name": "Baga Beach", "type": "Beach", "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=400&q=80"},
            {"name": "Old Goa Churches", "type": "Heritage", "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=400&q=80"},
            {"name": "Dudhsagar Waterfalls Hike", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "Water Sports at Calangute", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530870110042-98b2cb110834?w=400&q=80"},
            {"name": "Spice Plantation Tour", "type": "Cultural", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
            {"name": "Anjuna Flea Market", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
        ]
    },
    "Varanasi": {
        "country": "India", "emoji": "🇮🇳",
        "description": "The spiritual capital of India — ghats, rituals and ancient traditions.",
        "image": "https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=800&q=80",
        "activities": [
            {"name": "Ganga Aarti Ceremony", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=400&q=80"},
            {"name": "Boat Ride on Ganges", "type": "Experience", "image": "https://images.unsplash.com/photo-1516802273409-68526ee1bdd6?w=400&q=80"},
            {"name": "Kashi Vishwanath Temple", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1604931374105-b83e757232e8?w=400&q=80"},
            {"name": "Silk Weaving Workshop", "type": "Cultural", "image": "https://images.unsplash.com/photo-1558431382-27e303142255?w=400&q=80"},
            {"name": "Sarnath Buddhist Site", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=400&q=80"},
            {"name": "Old City Food Walk", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
        ]
    },
    "Kolkata": {
        "country": "India", "emoji": "🇮🇳",
        "description": "City of Joy — colonial charm, intellectual legacy and Bengali culture.",
        "image": "https://images.unsplash.com/photo-1558431382-27e303142255?w=800&q=80",
        "activities": [
            {"name": "Victoria Memorial", "type": "Heritage", "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=400&q=80"},
            {"name": "Howrah Bridge Walk", "type": "Landmark", "image": "https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=400&q=80"},
            {"name": "Kumartuli Artisan Quarter", "type": "Cultural", "image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80"},
            {"name": "Sundarbans Mangroves Tour", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
            {"name": "Bengali Street Food", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
            {"name": "Marble Palace", "type": "Heritage", "image": "https://images.unsplash.com/photo-1548013146-72479768bada?w=400&q=80"},
        ]
    },
    "Bangalore": {
        "country": "India", "emoji": "🇮🇳",
        "description": "Silicon Valley of India — tech hubs, craft beer and lush gardens.",
        "image": "https://images.unsplash.com/photo-1596176530529-78163a4f7af2?w=800&q=80",
        "activities": [
            {"name": "Lalbagh Botanical Garden", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "Bangalore Palace", "type": "Heritage", "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&q=80"},
            {"name": "Craft Beer Pub Crawl", "type": "Nightlife", "image": "https://images.unsplash.com/photo-1555658636-6e4a36218be7?w=400&q=80"},
            {"name": "ISKCON Temple", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1604931374105-b83e757232e8?w=400&q=80"},
            {"name": "MG Road Shopping", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
            {"name": "Nandi Hills Sunrise Trek", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
        ]
    },
    "Agra": {
        "country": "India", "emoji": "🇮🇳",
        "description": "Home of the Taj Mahal — the eternal monument to love.",
        "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=800&q=80",
        "activities": [
            {"name": "Taj Mahal at Sunrise", "type": "Heritage", "image": "https://images.unsplash.com/photo-1548013146-72479768bada?w=400&q=80"},
            {"name": "Agra Fort", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=400&q=80"},
            {"name": "Fatehpur Sikri", "type": "Heritage", "image": "https://images.unsplash.com/photo-1587474260584-136574528ed5?w=400&q=80"},
            {"name": "Marble Inlay Craft Workshop", "type": "Cultural", "image": "https://images.unsplash.com/photo-1558431382-27e303142255?w=400&q=80"},
            {"name": "Mehtab Bagh Garden", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "Petha Sweet Tasting", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
        ]
    },
    "Kochi": {
        "country": "India", "emoji": "🇮🇳",
        "description": "Gateway to Kerala — backwaters, spices and Portuguese-Dutch colonial heritage.",
        "image": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=800&q=80",
        "activities": [
            {"name": "Backwater Houseboat Cruise", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "Chinese Fishing Nets", "type": "Cultural", "image": "https://images.unsplash.com/photo-1516802273409-68526ee1bdd6?w=400&q=80"},
            {"name": "Kathakali Dance Show", "type": "Cultural", "image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80"},
            {"name": "Spice Markets Tour", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
            {"name": "Elephant Sanctuary Visit", "type": "Nature", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
            {"name": "Ayurveda Wellness Retreat", "type": "Wellness", "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=400&q=80"},
        ]
    },
    "Udaipur": {
        "country": "India", "emoji": "🇮🇳",
        "description": "City of Lakes — romantic palaces and royal Rajputana heritage.",
        "image": "https://images.unsplash.com/photo-1616422285623-13ff0162193c?w=800&q=80",
        "activities": [
            {"name": "Lake Pichola Boat Ride", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "City Palace Museum", "type": "Heritage", "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&q=80"},
            {"name": "Jag Mandir Island Visit", "type": "Landmark", "image": "https://images.unsplash.com/photo-1524230572899-a752b3835840?w=400&q=80"},
            {"name": "Saheliyon ki Bari Garden", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
            {"name": "Miniature Painting Workshop", "type": "Cultural", "image": "https://images.unsplash.com/photo-1558431382-27e303142255?w=400&q=80"},
            {"name": "Rooftop Lakeside Dining", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
        ]
    },
    "Paris": {
        "country": "France", "emoji": "🇫🇷",
        "description": "The City of Light — art, fashion and the world most iconic tower.",
        "image": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80",
        "activities": [
            {"name": "Eiffel Tower", "type": "Landmark", "image": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=400&q=80"},
            {"name": "Louvre Museum", "type": "Museum", "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=400&q=80"},
            {"name": "Seine River Cruise", "type": "Experience", "image": "https://images.unsplash.com/photo-1431274172761-fca41d930114?w=400&q=80"},
            {"name": "Montmartre Walk", "type": "Cultural", "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=400&q=80"},
            {"name": "Versailles Palace", "type": "Heritage", "image": "https://images.unsplash.com/photo-1584367122129-d5e9e234e85e?w=400&q=80"},
            {"name": "French Pastry Tour", "type": "Food", "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=400&q=80"},
        ]
    },
    "Tokyo": {
        "country": "Japan", "emoji": "🇯🇵",
        "description": "Futuristic megacity meets ancient tradition — a sensory overload.",
        "image": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=800&q=80",
        "activities": [
            {"name": "Shibuya Crossing", "type": "Landmark", "image": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=400&q=80"},
            {"name": "Senso-ji Temple", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1478436127897-769e1b3f0f36?w=400&q=80"},
            {"name": "Mount Fuji Day Trip", "type": "Nature", "image": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=400&q=80"},
            {"name": "Tsukiji Fish Market", "type": "Food", "image": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=400&q=80"},
            {"name": "Akihabara Electronics District", "type": "Shopping", "image": "https://images.unsplash.com/photo-1580130775562-0ef92da028de?w=400&q=80"},
            {"name": "TeamLab Borderless", "type": "Entertainment", "image": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=400&q=80"},
        ]
    },
    "London": {
        "country": "UK", "emoji": "🇬🇧",
        "description": "A global metropolis of history, theatre and world-class museums.",
        "image": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=800&q=80",
        "activities": [
            {"name": "Tower of London", "type": "Heritage", "image": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=400&q=80"},
            {"name": "British Museum", "type": "Museum", "image": "https://images.unsplash.com/photo-1534430480872-3498386e7856?w=400&q=80"},
            {"name": "Thames River Walk", "type": "Nature", "image": "https://images.unsplash.com/photo-1486299267070-83823f5448dd?w=400&q=80"},
            {"name": "West End Theatre Show", "type": "Entertainment", "image": "https://images.unsplash.com/photo-1503095396549-807759245b35?w=400&q=80"},
            {"name": "Portobello Road Market", "type": "Shopping", "image": "https://images.unsplash.com/photo-1530521954074-e64f6810b32d?w=400&q=80"},
            {"name": "Afternoon Tea Ritual", "type": "Food", "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80"},
        ]
    },
    "New York": {
        "country": "USA", "emoji": "🇺🇸",
        "description": "The city that never sleeps — culture, finance and iconic skylines.",
        "image": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800&q=80",
        "activities": [
            {"name": "Central Park", "type": "Nature", "image": "https://images.unsplash.com/photo-1568515387631-8b650bbcdb90?w=400&q=80"},
            {"name": "Statue of Liberty", "type": "Landmark", "image": "https://images.unsplash.com/photo-1485738422979-f5c462d49f74?w=400&q=80"},
            {"name": "Times Square at Night", "type": "Landmark", "image": "https://images.unsplash.com/photo-1534430480872-3498386e7856?w=400&q=80"},
            {"name": "MoMA Museum", "type": "Museum", "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=400&q=80"},
            {"name": "Brooklyn Bridge Walk", "type": "Experience", "image": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=400&q=80"},
            {"name": "NYC Pizza & Bagels Tour", "type": "Food", "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=400&q=80"},
        ]
    },
    "Dubai": {
        "country": "UAE", "emoji": "🇦🇪",
        "description": "Futuristic luxury in the desert — record-breakers and gold souks.",
        "image": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=800&q=80",
        "activities": [
            {"name": "Burj Khalifa Observatory", "type": "Landmark", "image": "https://images.unsplash.com/photo-1548813827-0d47b8700d09?w=400&q=80"},
            {"name": "Desert Dune Safari", "type": "Adventure", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
            {"name": "Gold Souk", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
            {"name": "Dubai Creek Dhow Cruise", "type": "Experience", "image": "https://images.unsplash.com/photo-1516802273409-68526ee1bdd6?w=400&q=80"},
            {"name": "Ski Dubai Indoor Slopes", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530870110042-98b2cb110834?w=400&q=80"},
            {"name": "Dubai Mall Aquarium", "type": "Entertainment", "image": "https://images.unsplash.com/photo-1580130775562-0ef92da028de?w=400&q=80"},
        ]
    },
    "Barcelona": {
        "country": "Spain", "emoji": "🇪🇸",
        "description": "Gaudi, beaches, tapas and Catalan fire all in one vibrant city.",
        "image": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=800&q=80",
        "activities": [
            {"name": "Sagrada Familia", "type": "Landmark", "image": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=400&q=80"},
            {"name": "Park Guell", "type": "Nature", "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=400&q=80"},
            {"name": "La Boqueria Food Market", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
            {"name": "Barceloneta Beach", "type": "Beach", "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=400&q=80"},
            {"name": "Gothic Quarter Walk", "type": "Cultural", "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=400&q=80"},
            {"name": "Flamenco Dance Show", "type": "Entertainment", "image": "https://images.unsplash.com/photo-1503095396549-807759245b35?w=400&q=80"},
        ]
    },
    "Singapore": {
        "country": "Singapore", "emoji": "🇸🇬",
        "description": "Garden city-state — food paradise, futuristic gardens and heritage shophouses.",
        "image": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=800&q=80",
        "activities": [
            {"name": "Gardens by the Bay", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
            {"name": "Marina Bay Sands Rooftop", "type": "Landmark", "image": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=400&q=80"},
            {"name": "Hawker Centre Food Tour", "type": "Food", "image": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=400&q=80"},
            {"name": "Sentosa Island Beach", "type": "Beach", "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=400&q=80"},
            {"name": "Chinatown Heritage Walk", "type": "Cultural", "image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80"},
            {"name": "Night Safari Zoo", "type": "Nature", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
        ]
    },
    "Rome": {
        "country": "Italy", "emoji": "🇮🇹",
        "description": "The Eternal City — emperors, art and the finest pasta on earth.",
        "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=800&q=80",
        "activities": [
            {"name": "Colosseum Tour", "type": "Heritage", "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=400&q=80"},
            {"name": "Vatican Museums & Sistine Chapel", "type": "Museum", "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=400&q=80"},
            {"name": "Trevi Fountain", "type": "Landmark", "image": "https://images.unsplash.com/photo-1584367122129-d5e9e234e85e?w=400&q=80"},
            {"name": "Roman Pasta Making Class", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
            {"name": "Roman Forum Walk", "type": "Heritage", "image": "https://images.unsplash.com/photo-1529253355930-ddbe423a2ac7?w=400&q=80"},
            {"name": "Trastevere Evening Stroll", "type": "Experience", "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=400&q=80"},
        ]
    },
    "Bangkok": {
        "country": "Thailand", "emoji": "🇹🇭",
        "description": "Vibrant temples, street food, rooftop bars and frenetic markets.",
        "image": "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=800&q=80",
        "activities": [
            {"name": "Grand Palace & Wat Phra Kaew", "type": "Heritage", "image": "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=400&q=80"},
            {"name": "Floating Market Tour", "type": "Cultural", "image": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80"},
            {"name": "Yaowarat Street Food", "type": "Food", "image": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=400&q=80"},
            {"name": "Traditional Thai Massage", "type": "Wellness", "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=400&q=80"},
            {"name": "Chao Phraya River Cruise", "type": "Experience", "image": "https://images.unsplash.com/photo-1516802273409-68526ee1bdd6?w=400&q=80"},
            {"name": "Chatuchak Weekend Market", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
        ]
    },
    "Amsterdam": {
        "country": "Netherlands", "emoji": "🇳🇱",
        "description": "Canals, bicycles and the world best museums in one charming city.",
        "image": "https://images.unsplash.com/photo-1512470876302-972faa2aa9a4?w=800&q=80",
        "activities": [
            {"name": "Anne Frank House", "type": "Museum", "image": "https://images.unsplash.com/photo-1534430480872-3498386e7856?w=400&q=80"},
            {"name": "Canal Boat Tour", "type": "Experience", "image": "https://images.unsplash.com/photo-1512470876302-972faa2aa9a4?w=400&q=80"},
            {"name": "Rijksmuseum", "type": "Museum", "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=400&q=80"},
            {"name": "Keukenhof Tulip Gardens", "type": "Nature", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400&q=80"},
            {"name": "City Cycling Tour", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530521954074-e64f6810b32d?w=400&q=80"},
            {"name": "Vondelpark Picnic", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
        ]
    },
    "Bali": {
        "country": "Indonesia", "emoji": "🇮🇩",
        "description": "Island of the Gods — rice terraces, surf and spiritual temples.",
        "image": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800&q=80",
        "activities": [
            {"name": "Tanah Lot Temple", "type": "Spiritual", "image": "https://images.unsplash.com/photo-1604931374105-b83e757232e8?w=400&q=80"},
            {"name": "Ubud Rice Terraces Trek", "type": "Nature", "image": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=400&q=80"},
            {"name": "Surfing at Kuta Beach", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530870110042-98b2cb110834?w=400&q=80"},
            {"name": "Balinese Cooking Class", "type": "Food", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80"},
            {"name": "Sacred Monkey Forest", "type": "Nature", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
            {"name": "Spa and Healing Retreat", "type": "Wellness", "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=400&q=80"},
        ]
    },
    "Istanbul": {
        "country": "Turkey", "emoji": "🇹🇷",
        "description": "Where East meets West — grand bazaars, mosques and Bosphorus views.",
        "image": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=800&q=80",
        "activities": [
            {"name": "Hagia Sophia", "type": "Heritage", "image": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=400&q=80"},
            {"name": "Grand Bazaar Shopping", "type": "Shopping", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
            {"name": "Bosphorus Sunset Cruise", "type": "Experience", "image": "https://images.unsplash.com/photo-1516802273409-68526ee1bdd6?w=400&q=80"},
            {"name": "Turkish Hammam Bath", "type": "Wellness", "image": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=400&q=80"},
            {"name": "Topkapi Palace", "type": "Heritage", "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&q=80"},
            {"name": "Turkish Street Food", "type": "Food", "image": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=400&q=80"},
        ]
    },
    "Sydney": {
        "country": "Australia", "emoji": "🇦🇺",
        "description": "Iconic harbour, world-class beaches and outdoor lifestyle Down Under.",
        "image": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=800&q=80",
        "activities": [
            {"name": "Opera House Tour", "type": "Landmark", "image": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=400&q=80"},
            {"name": "Bondi to Coogee Walk", "type": "Nature", "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=400&q=80"},
            {"name": "Harbour Bridge Climb", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530870110042-98b2cb110834?w=400&q=80"},
            {"name": "Blue Mountains Day Trip", "type": "Nature", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80"},
            {"name": "Taronga Zoo", "type": "Nature", "image": "https://images.unsplash.com/photo-1591985666643-9b10e5e00bcb?w=400&q=80"},
            {"name": "Manly Beach Surf Lesson", "type": "Adventure", "image": "https://images.unsplash.com/photo-1530870110042-98b2cb110834?w=400&q=80"},
        ]
    },
}

# ────────────────────────────────────
# TRIPS ENDPOINTS
# ────────────────────────────────────

@api.route('/trips', methods=['POST'])
@login_required
def create_trip_api():
    try:
        data = request.get_json()
        trip = Trip(
            title=data.get('title', 'Untitled Trip'),
            description=data.get('description', ''),
            start_date=datetime.fromisoformat(data['start_date']) if data.get('start_date') else None,
            end_date=datetime.fromisoformat(data['end_date']) if data.get('end_date') else None,
            user_id=current_user.id
        )
        db.session.add(trip)
        db.session.commit()
        return jsonify({'success': True, 'trip': trip.to_dict()}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/trips/<int:trip_id>', methods=['GET'])
@login_required
def get_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    return jsonify({'success': True, 'trip': trip.to_dict()})


@api.route('/trips/<int:trip_id>', methods=['PUT'])
@login_required
def update_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    data = request.get_json()
    trip.title = data.get('title', trip.title)
    trip.description = data.get('description', trip.description)
    if data.get('start_date'):
        trip.start_date = datetime.fromisoformat(data['start_date'])
    if data.get('end_date'):
        trip.end_date = datetime.fromisoformat(data['end_date'])
    db.session.commit()
    return jsonify({'success': True, 'trip': trip.to_dict()})


@api.route('/trips/<int:trip_id>', methods=['DELETE'])
@login_required
def delete_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    db.session.delete(trip)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Trip deleted'})


# ────────────────────────────────────
# STOPS ENDPOINTS
# ────────────────────────────────────

@api.route('/trip/<int:trip_id>/stops', methods=['GET'])
@login_required
def get_stops(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    stops = Stop.query.filter_by(trip_id=trip_id).order_by(Stop.id).all()
    return jsonify({'success': True, 'stops': [stop.to_dict() for stop in stops]})


@api.route('/trip/<int:trip_id>/stops', methods=['POST'])
@login_required
def add_stop(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    try:
        data = request.get_json()
        stop = Stop(
            trip_id=trip_id,
            city_name=data.get('city_name'),
            arrival_date=datetime.fromisoformat(data['arrival_date']) if data.get('arrival_date') else None,
            departure_date=datetime.fromisoformat(data['departure_date']) if data.get('departure_date') else None,
            budget=float(data.get('budget', 0)),
            notes=data.get('notes', '')
        )
        db.session.add(stop)
        db.session.commit()
        return jsonify({'success': True, 'stop': stop.to_dict()}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/trip/<int:trip_id>/stops/<int:stop_id>', methods=['GET'])
@login_required
def get_stop(trip_id, stop_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    stop = Stop.query.get_or_404(stop_id)
    return jsonify({'success': True, 'stop': stop.to_dict()})


@api.route('/trip/<int:trip_id>/stops/<int:stop_id>', methods=['PUT'])
@login_required
def update_stop(trip_id, stop_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    stop = Stop.query.get_or_404(stop_id)
    data = request.get_json()
    stop.city_name = data.get('city_name', stop.city_name)
    stop.budget = float(data.get('budget', stop.budget))
    stop.notes = data.get('notes', stop.notes)
    if data.get('arrival_date'):
        stop.arrival_date = datetime.fromisoformat(data['arrival_date'])
    if data.get('departure_date'):
        stop.departure_date = datetime.fromisoformat(data['departure_date'])
    db.session.commit()
    return jsonify({'success': True, 'stop': stop.to_dict()})


@api.route('/trip/<int:trip_id>/stops/<int:stop_id>', methods=['DELETE'])
@login_required
def delete_stop(trip_id, stop_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    stop = Stop.query.get_or_404(stop_id)
    db.session.delete(stop)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Stop deleted'})


# ────────────────────────────────────
# BUDGET ENDPOINT
# ────────────────────────────────────

@api.route('/trip/<int:trip_id>/budget', methods=['GET'])
@login_required
def get_budget(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    stops = Stop.query.filter_by(trip_id=trip_id).all()
    total_budget = sum(stop.budget for stop in stops)
    breakdown = {stop.city_name: stop.budget for stop in stops}
    return jsonify({
        'success': True,
        'total': total_budget,
        'breakdown': breakdown,
        'by_stop': [{'city': stop.city_name, 'budget': stop.budget} for stop in stops]
    })


# ────────────────────────────────────
# CITY EXPLORER ENDPOINTS  (NEW)
# ────────────────────────────────────

@api.route('/cities', methods=['GET'])
@login_required
def get_all_cities():
    """Return all cities with metadata and images"""
    result = []
    for name, data in CITIES.items():
        result.append({
            'name': name,
            'country': data['country'],
            'emoji': data['emoji'],
            'description': data['description'],
            'image': data['image'],
            'activity_count': len(data['activities'])
        })
    return jsonify({'success': True, 'cities': result})


@api.route('/cities/<path:city_name>', methods=['GET'])
@login_required
def get_city(city_name):
    """Return detailed info + activities with images for a city"""
    matched = None
    for name, data in CITIES.items():
        if name.lower() == city_name.lower():
            matched = (name, data)
            break
    if not matched:
        return jsonify({'success': False, 'error': 'City not found'}), 404
    name, data = matched
    return jsonify({
        'success': True,
        'city': {
            'name': name,
            'country': data['country'],
            'emoji': data['emoji'],
            'description': data['description'],
            'image': data['image'],
            'activities': data['activities']
        }
    })


@api.route('/search/city/<query>', methods=['GET'])
@login_required
def search_city(query):
    """Search cities — includes 10 Indian cities + 14 global cities"""
    results = []
    for name, data in CITIES.items():
        if query.lower() in name.lower() or query.lower() in data['country'].lower():
            results.append({
                'name': name,
                'country': data['country'],
                'emoji': data['emoji'],
                'description': data['description'],
                'image': data['image'],
                'activity_count': len(data['activities'])
            })
    return jsonify({'success': True, 'results': results[:8]})
