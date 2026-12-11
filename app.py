from html import escape
import random

import streamlit as st


TRAP_COUNT = 16
HIGH_TRAP_COUNT = 8
LOW_NUMBER_RANGE = range(1, 81)
HIGH_NUMBER_RANGE = range(81, 101)
NUMBER_RANGE = range(1, 101)


def new_game(
    mode: str,
    player_one: str,
    player_two: str,
    force_100_trap: bool = False,
) -> dict:
    high_traps = random.sample(list(HIGH_NUMBER_RANGE), HIGH_TRAP_COUNT)
    if force_100_trap and 100 not in high_traps:
        high_traps[random.randrange(len(high_traps))] = 100

    traps = set(high_traps)
    traps.update(
        random.sample(
            list(LOW_NUMBER_RANGE),
            TRAP_COUNT - HIGH_TRAP_COUNT,
        )
    )
    return {
        "mode": mode,
        "players": [player_one, player_two],
        "traps": traps,
        "phase": "player_one",
        "choices": {},
    }


def get_winner(game: dict) -> str | None:
    player_one, player_two = game["players"]
    score_one = game["choices"][player_one]
    score_two = game["choices"][player_two]
    trap_one = score_one in game["traps"]
    trap_two = score_two in game["traps"]

    if trap_one or trap_two:
        if trap_one and not trap_two:
            return player_two
        if trap_two and not trap_one:
            return player_one
        return None
    if score_one > score_two:
        return player_one
    if score_two > score_one:
        return player_two
    return None


def record_completed_game(game: dict) -> None:
    player_one, player_two = game["players"]
    history = st.session_state.history
    if 100 in game["traps"]:
        st.session_state.games_without_100_trap = 0
    else:
        st.session_state.games_without_100_trap += 1

    history.insert(
        0,
        {
            "players": [player_one, player_two],
            "choices": [
                game["choices"][player_one],
                game["choices"][player_two],
            ],
            "winner": get_winner(game),
        },
    )
    del history[5:]


def show_result(game: dict) -> None:
    player_one, player_two = game["players"]
    score_one = game["choices"][player_one]
    score_two = game["choices"][player_two]
    trap_one = score_one in game["traps"]
    trap_two = score_two in game["traps"]
    winner = get_winner(game)

    st.subheader("The big reveal!")

    if trap_one and trap_two:
        st.info("💥 Double trouble! You both found a trap. It's a draw!")
        st.snow()
    elif trap_one:
        st.success(f"🏆 {player_two} wins! {player_one} landed on a trap.")
        st.balloons()
    elif trap_two:
        st.success(f"🏆 {player_one} wins! {player_two} landed on a trap.")
        st.balloons()
    elif score_one == score_two:
        st.info("🤝 Same number! It's a draw!")
        st.snow()
    elif score_one > score_two:
        st.success(f"🏆 {player_one} wins with the bigger number!")
        st.balloons()
    else:
        st.success(f"🏆 {player_two} wins with the bigger number!")
        st.balloons()

    cards = st.columns(2)
    for column, player, score, found_trap in (
        (cards[0], player_one, score_one, trap_one),
        (cards[1], player_two, score_two, trap_two),
    ):
        is_winner = player == winner
        if found_trap:
            status = f"💥 You picked a trap: {score}!"
            status_color = "#b42318"
        elif is_winner:
            status = "🏆 Winner!"
            status_color = "#16803c"
        elif winner is None:
            status = "🤝 It's a draw!"
            status_color = "#6941c6"
        else:
            status = "✨ Safe pick!"
            status_color = "#475467"
        border_color = "#f4b740" if is_winner else "#e8ddff"
        background = "#fff9e8" if is_winner else "#ffffff"
        column.markdown(
            f"""
            <div style="background:{background};border:3px solid {border_color};
                border-radius:20px;padding:20px;text-align:center;min-height:145px">
                <div style="font-size:1.15rem;font-weight:700">{escape(player)}</div>
                <div style="font-size:2.6rem;font-weight:800;color:#5433a5;
                    line-height:1.3">{score}</div>
                <div style="font-weight:700;color:{status_color}">{status}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    traps = ", ".join(str(number) for number in sorted(game["traps"]))
    st.caption(f"The sneaky trap numbers were: {traps}")


def show_tournament_history() -> None:
    history = st.session_state.history
    st.subheader("🏆 Tournament board")
    st.caption(f"Showing the latest {len(history)} of 5 games")

    if not history:
        st.info("Finish a game to start your tournament!")
        return

    standings = {}
    for match in history:
        for player in match["players"]:
            standings.setdefault(player, {"wins": 0, "games": 0})
            standings[player]["games"] += 1
        if match["winner"] is not None:
            standings[match["winner"]]["wins"] += 1

    st.markdown("#### Player standings")
    for rank, (player, record) in enumerate(
        sorted(
            standings.items(),
            key=lambda item: (-item[1]["wins"], item[0].casefold()),
        ),
        start=1,
    ):
        medal = ("🥇", "🥈", "🥉")[rank - 1] if rank <= 3 else "🎯"
        st.markdown(
            f"{medal} **{escape(player)}** — {record['wins']} wins "
            f"({record['games']} games)"
        )

    st.markdown("#### Recent games")
    for index, match in enumerate(history, start=1):
        player_one, player_two = match["players"]
        score_one, score_two = match["choices"]
        if match["winner"] is None:
            outcome = "🤝 Draw"
        else:
            outcome = f"🏆 {escape(match['winner'])} won"
        st.markdown(
            f"**Game {index}:** {escape(player_one)} {score_one} – "
            f"{escape(player_two)} {score_two}<br>{outcome}",
            unsafe_allow_html=True,
        )


def start_with_new_players() -> None:
    st.session_state.game = None
    st.session_state.player_one_name = ""
    st.session_state.player_two_name = ""
    st.session_state.game_mode = "Play with a friend"


st.set_page_config(page_title="Number Adventure", page_icon="🎯", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(145deg, #fff8df 0%, #f1f8ff 55%, #f4edff 100%);
    }
    h1 { color: #5433a5; text-align: center; }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 2px solid #e8ddff;
        border-radius: 18px;
        padding: 14px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 14px;
        font-weight: 700;
        min-height: 48px;
    }
    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 2rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "game" not in st.session_state:
    st.session_state.game = None
if "history" not in st.session_state:
    st.session_state.history = []
if "games_without_100_trap" not in st.session_state:
    st.session_state.games_without_100_trap = 0

game_column, tournament_column = st.columns([2, 1], gap="large")

with game_column:
    st.title("🎯 Number Adventure")
    st.markdown(
        "<p style='text-align:center;font-size:1.15rem'>Pick a number, dodge the traps, and try to win!</p>",
        unsafe_allow_html=True,
    )

    with st.expander("📖 How to play", expanded=True):
        st.markdown(
            """
            1. Pick a number from **1 to 100**.
            2. There are **16 secret traps**: 8 from 1–80 and 8 from 81–100.
            3. High numbers are riskier, so 100 might be a trap!
            4. If only one player picks a trap, the other player wins!
            5. If both pick traps, it's a draw.
            6. If neither picks a trap, the biggest number wins. Same numbers mean a draw!
            """
        )

    if st.session_state.game is None:
        with st.form("start_game"):
            mode = st.radio(
                "Who are you playing with?",
                ["Play with a friend", "Play with the computer"],
                horizontal=True,
                key="game_mode",
            )
            player_one = st.text_input(
                "Your name", max_chars=24, key="player_one_name"
            ).strip()

            if mode == "Play with a friend":
                player_two = st.text_input(
                    "Friend's name", max_chars=24, key="player_two_name"
                ).strip()
            else:
                player_two = "Computer 🤖"

            start = st.form_submit_button(
                "🚀 Start the game!", use_container_width=True
            )

        if start:
            if not player_one:
                st.error("Please enter your name to start.")
            elif mode == "Play with a friend" and not player_two:
                st.error("Please enter your friend's name to start.")
            else:
                st.session_state.game = new_game(
                    mode,
                    player_one,
                    player_two,
                    force_100_trap=st.session_state.games_without_100_trap >= 2,
                )
                st.rerun()

    else:
        game = st.session_state.game
        player_one, player_two = game["players"]

        if game["phase"] == "player_one":
            st.subheader(f"🌟 {player_one}, it's your turn!")
            with st.form("player_one_pick"):
                choice = st.select_slider(
                    "Choose your lucky number",
                    options=list(NUMBER_RANGE),
                    value=50,
                )
                submitted = st.form_submit_button(
                    "🔒 Lock in my number!", use_container_width=True
                )

            if submitted:
                game["choices"][player_one] = choice
                if game["mode"] == "Play with a friend":
                    game["phase"] = "player_two"
                else:
                    game["choices"][player_two] = random.choice(
                        list(NUMBER_RANGE)
                    )
                    game["phase"] = "result"
                    record_completed_game(game)
                st.rerun()

        elif game["phase"] == "player_two":
            st.subheader(f"🌟 {player_two}, it's your turn!")
            st.info(
                "Pass the screen to the next player. No peeking at the first number! 🙈"
            )
            with st.form("player_two_pick"):
                choice = st.select_slider(
                    "Choose your lucky number",
                    options=list(NUMBER_RANGE),
                    value=50,
                )
                submitted = st.form_submit_button(
                    "🔒 Lock in my number!", use_container_width=True
                )

            if submitted:
                game["choices"][player_two] = choice
                game["phase"] = "result"
                record_completed_game(game)
                st.rerun()

        elif game["phase"] == "result":
            show_result(game)
            rematch, fresh_game = st.columns(2)
            if rematch.button("🎮 Play again with same players", use_container_width=True):
                st.session_state.game = new_game(
                    game["mode"],
                    player_one,
                    player_two,
                    force_100_trap=st.session_state.games_without_100_trap >= 2,
                )
                st.rerun()
            fresh_game.button(
                "👋 Start with new players",
                use_container_width=True,
                on_click=start_with_new_players,
            )

with tournament_column:
    show_tournament_history()
