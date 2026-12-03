import math
import random

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Probability Lab", page_icon="🎲", layout="wide")
st.title("Probability Lab")
st.write("Explore how often an event occurs across repeated trials. Compare the mathematical prediction with a simulation.")

with st.sidebar:
    st.header("Experiment settings")
    preset = st.selectbox("Experiment", ["Coin toss", "Rolling a six", "Custom probability"])
    if preset == "Custom probability":
        probability = st.slider("Probability of success per trial", 0.0, 1.0, 0.30, 0.01)
    else:
        probability = 0.5 if preset == "Coin toss" else 1 / 6
        st.caption("Success means heads." if preset == "Coin toss" else "Success means rolling a six.")
    trials = st.slider("Trials per experiment", 1, 60, 12)
    target = st.slider("Target number of successes", 0, trials, min(6, trials))
    repetitions = st.slider("Simulated experiments", 100, 10000, 2000, 100)
    seed = st.number_input("Random seed", min_value=0, max_value=1000000, value=42, step=1)

@st.cache_data
def run_experiment(trials, probability, repetitions, seed):
    rng = random.Random(seed)
    counts = [0] * (trials + 1)
    for _ in range(repetitions):
        successes = sum(rng.random() < probability for _ in range(trials))
        counts[successes] += 1
    theory = [
        math.comb(trials, k) * probability**k * (1 - probability)**(trials - k)
        for k in range(trials + 1)
    ]
    return pd.DataFrame({
        "Successes": range(trials + 1),
        "Theoretical probability": theory,
        "Simulated frequency": [count / repetitions for count in counts],
    })

results = run_experiment(trials, probability, repetitions, int(seed))
theory = results.loc[target, "Theoretical probability"]
simulation = results.loc[target, "Simulated frequency"]
st.subheader(f"Chance of exactly {target} successes in {trials} trials")
left, middle, right = st.columns(3)
left.metric("Theoretical probability", f"{theory:.2%}")
middle.metric("Simulated frequency", f"{simulation:.2%}")
right.metric("Absolute difference", f"{abs(theory - simulation) * 100:.2f} pp", help="pp means percentage points.")

st.subheader("Distribution of successes")
st.line_chart(results, x="Successes", y=["Theoretical probability", "Simulated frequency"], y_label="Probability or relative frequency")
st.download_button("Download results CSV", results.to_csv(index=False), "probability_results.csv", "text/csv")

with st.expander("How the calculation works"):
    st.write("The binomial model assumes a fixed number of independent trials with the same probability of success each time.")
    st.latex(r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}")
    st.write("Here, n is the number of trials, k is the number of successes, and p is the probability of success per trial. Try increasing the number of experiments and observe how the simulated frequencies change.")
