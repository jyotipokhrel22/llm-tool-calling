import random

def get_weather(city: str) -> str:
    # Example static response
    weather_conditions = ["sunny", "rainy", "cloudy", "windy"]
    temp = random.randint(15, 30)
    condition = random.choice(weather_conditions)
    return f"The weather in {city} is {temp}°C and {condition}."

def dictionary_lookup(word: str, type_: str = "definition") -> str:
    # Example dictionary
    dictionary = {
        "benevolent": {
            "definition": "Showing kind and charitable behavior",
            "synonym": "kind, charitable, generous",
            "antonym": "malevolent, cruel"
        },
        "fast": {
            "definition": "Moving or capable of moving at high speed",
            "synonym": "quick, rapid, speedy",
            "antonym": "slow, sluggish"
        }
    }
    word_lower = word.lower()
    if word_lower in dictionary and type_ in dictionary[word_lower]:
        return dictionary[word_lower][type_]
    return f"No {type_} found for {word}"

def plan_day(city: str, mood: str = "neutral", time: str = "morning") -> str:
    suggestions = {
        "morning": ["go for a walk", "have breakfast", "read a book"],
        "afternoon": ["work on a project", "visit a café", "exercise"],
        "evening": ["relax with music", "cook dinner", "call a friend"]
    }
    activities = suggestions.get(time.lower(), ["take a break"])
    return f"Since it's {time} in {city} and you're feeling {mood}, you could {random.choice(activities)}."