import streamlit as st
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="PocketBite - Personalized Meal Planner", layout="wide")

# Custom CSS
st.markdown("""
    <style>
        .main { background-color: #f9f9f9; padding: 2rem; }
        h1 { color: #2c3e50; font-size: 2.5rem; text-align: center; }
        h2, h3 { color: #34495e; }
        .stButton > button { background-color: #27ae60; color: white; border-radius: 8px; padding: 0.6rem 1.2rem; font-weight: bold; }
        .stButton > button:hover { background-color: #219653; }
        .stSuccess { background-color: #d4edda; color: #155724; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
        .stWarning { background-color: #fff3cd; color: #856404; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
        .stError { background-color: #f8d7da; color: #721c24; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
        .card { background-color: white; border-radius: 12px; padding: 1.5rem; box-shadow: 0 4px 12px rgba(0,0,0,0.08); margin-bottom: 1.5rem; }
    </style>
""", unsafe_allow_html=True)

# Session state
if "step" not in st.session_state:
    st.session_state.step = 1

if "selected_foods" not in st.session_state:
    st.session_state.selected_foods = []

if "budget" not in st.session_state:
    st.session_state.budget = 70.0

# Ingredients & Prices
base_ingredients = [
    "Rice", "Beans", "Eggs", "Bread", "Pasta", "Tomato", "Onion",
    "Oil", "Milk", "Cheese", "Potato", "Oats", "Canned Beans",
    "Peanut Butter", "Corn Flour"
]

prices = {
    "Rice": 4.5, "Beans": 2.75, "Canned Beans": 1.55, "Eggs": 4.35,
    "Bread": 3.6, "Pasta": 2.86, "Tomato": 4.9, "Onion": 3.07,
    "Oil": 4.5, "Milk": 1.06, "Cheese": 12.9, "Potato": 2.94,
    "Oats": 2.85, "Peanut Butter": 3.2, "Corn Flour": 1.5
}

# Recipes
recipes = [
    {"name": "Plain Rice", "ingredients": {"Rice": 0.3, "Oil": 0.01}, "time": 20},
    {"name": "Boiled Rice", "ingredients": {"Rice": 0.3}, "time": 20},
    {"name": "Plain Beans", "ingredients": {"Beans": 0.3, "Oil": 0.01}, "time": 25},
    {"name": "Boiled Beans", "ingredients": {"Beans": 0.3}, "time": 25},
    {"name": "Rice + Beans Basic", "ingredients": {"Rice": 0.3, "Beans": 0.2, "Onion": 0.1, "Tomato": 0.1}, "time": 30},
    {"name": "Scrambled Eggs & Toast", "ingredients": {"Eggs": 0.25, "Bread": 0.2, "Oil": 0.01}, "time": 10},
    {"name": "Pasta with Tomato Sauce", "ingredients": {"Pasta": 0.25, "Tomato": 0.3, "Onion": 0.1, "Oil": 0.02}, "time": 20},
    {"name": "Oats with Milk", "ingredients": {"Oats": 0.2, "Milk": 0.3}, "time": 5},
    {"name": "Peanut Butter Sandwich", "ingredients": {"Bread": 0.2, "Peanut Butter": 0.1}, "time": 5},
    {"name": "Boiled Potato Salad", "ingredients": {"Potato": 0.5, "Onion": 0.1, "Oil": 0.01}, "time": 25},
    {"name": "Cheese Toast", "ingredients": {"Bread": 0.2, "Cheese": 0.1}, "time": 8},
]

# PHASE 1: Select Ingredients
if st.session_state.step == 1:
    st.title("🍲 PocketBite - Personalized Meal Planner")
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown('<h1 class="welcome-title">Welcome to PocketBite!</h1>', unsafe_allow_html=True)
    st.markdown('<p class="welcome-text">Select the ingredients you have or prefer. Your plan will be built only with what you choose.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    selected = st.multiselect(
        "Available/Preferred Ingredients:",
        options=base_ingredients,
        default=st.session_state.selected_foods,
        placeholder="Select multiple"
    )

    if selected:
        st.markdown("**Selected:** " + " • ".join(selected))
        st.caption(f"Selected: {len(selected)}")

    if st.button("Next: Set Budget →", type="primary", use_container_width=True):
        if selected:
            st.session_state.selected_foods = selected
            st.session_state.step = 2
            st.rerun()
        else:
            st.warning("Select at least some ingredients!")

# PHASE 2: Budget
elif st.session_state.step == 2:
    st.title("💰 PocketBite - Weekly Budget")
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown(f"<h3>Your Ingredients ({len(st.session_state.selected_foods)})</h3>", unsafe_allow_html=True)
    st.write(", ".join(st.session_state.selected_foods))
    st.markdown("</div>", unsafe_allow_html=True)

    budget = st.slider(
        "Weekly Budget (USD)",
        min_value=30.0, max_value=300.0, value=st.session_state.budget, step=5.0,
        format="$%.2f"
    )
    
    meals_per_week = 7 * 3
    per_meal = budget / meals_per_week
    st.markdown(f"**Budget:** ${budget:.2f}")
    st.caption(f"≈ **${per_meal:.2f} per meal**")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Generate Plan →", type="primary", use_container_width=True):
            st.session_state.budget = budget
            st.session_state.step = 3
            st.rerun()
    with col2:
        if st.button("Back to Ingredients"):
            st.session_state.step = 1
            st.rerun()

# PHASE 3: Generate Plan (versão muito mais variada)
elif st.session_state.step == 3:
    st.title("📅 PocketBite - Your Weekly Plan")
    
    st.success("Plan generated!")

    selected_set = set(st.session_state.selected_foods)

    # 1. Perfect match
    perfect = [r for r in recipes if set(r["ingredients"].keys()).issubset(selected_set)]

    # 2. Partial match (at least 1 ingredient in common)
    partial = [r for r in recipes if any(ing in selected_set for ing in r["ingredients"])]

    # 3. Fallback plain version
    fallback = []
    if selected_set:
        main_ing = random.choice(list(selected_set))
        fallback.append({
            "name": f"Plain {main_ing}",
            "ingredients": {main_ing: 0.3},
            "time": 20
        })

    # Combine: prefer perfect, then partial, then fallback
    viable_recipes = perfect or partial or fallback

    if not viable_recipes:
        st.error("No recipes could be generated. Add more ingredients.")
        st.stop()

    # Shuffle para máxima variedade
    random.shuffle(viable_recipes)

    plan = []
    total_cost = 0.0
    shopping = {}
    last_recipe = None  # para evitar repetição consecutiva

    for day in range(1, 8):
        for meal_num in range(1, 4):
            # Evita repetir a mesma receita consecutivamente
            candidates = [r for r in viable_recipes if r != last_recipe]
            if not candidates:
                candidates = viable_recipes
            recipe = random.choice(candidates)
            last_recipe = recipe

            cost = sum(qty * prices.get(ing, 1.0) for ing, qty in recipe["ingredients"].items())
            total_cost += cost

            plan.append({
                "Day": f"Day {day}",
                "Meal": f"Meal {meal_num}",
                "Recipe": recipe["name"],
                "Time": f"{recipe['time']} min",
                "Est. Cost": cost
            })

            for ing, qty in recipe["ingredients"].items():
                shopping[ing] = shopping.get(ing, 0) + qty

    df_plan = pd.DataFrame(plan)

    perc_used = (total_cost / st.session_state.budget) * 100 if st.session_state.budget > 0 else 0
    progress_value = min(max(perc_used / 100, 0.0), 1.0)

    st.subheader(f"Total Estimated Cost: ${total_cost:.2f}")
    st.progress(progress_value)
    st.caption(f"Budget used: {perc_used:.1f}%")

    if perc_used > 100:
        st.error(f"Over budget by {perc_used - 100:.1f}%!")
    elif perc_used > 80:
        st.warning("Close to limit!")
    else:
        st.success("Great! Room left.")

    st.subheader("Your Weekly Meal Plan")
    st.dataframe(
        df_plan.style.format({"Est. Cost": "${:,.2f}"}),
        use_container_width=True
    )

    st.subheader("Shopping List")
    shopping_df = pd.DataFrame(
        [(ing, f"{qty:.2f}") for ing, qty in shopping.items()],
        columns=["Ingredient", "Approx Quantity"]
    )
    st.table(shopping_df)

    if st.button("Export Plan to TXT"):
        dt = datetime.now().strftime("%Y-%m-%d")
        filename = f"pocketbite_plan_{dt}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("PocketBite - Your Weekly Plan\n\n")
            f.write(f"Budget: ${st.session_state.budget:.2f}\n")
            f.write(f"Selected ingredients: {', '.join(st.session_state.selected_foods)}\n\n")
            f.write("Meal Plan:\n")
            f.write(df_plan.to_string(index=False))
            f.write("\nShopping List:\n")
            for ing, qty in shopping.items():
                f.write(f"- {ing}: {qty:.2f}\n")
        st.success(f"Saved as {filename}!")

    if st.button("Start Over"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()