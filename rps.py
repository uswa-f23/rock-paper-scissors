import cv2 
import random
import mediapipe as mp
import tkinter as tk
from PIL import Image, ImageTk

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

player_score = 0
ai_score = 0
moves = ["rock", "paper", "scissors"]

player_history = {"rock": 0, "paper": 0, "scissors": 0}
last_player_move = None   
current_ai_move = random.choice(moves)  

# Tkinter Setup
root = tk.Tk()
root.title("Rock Paper Scissors")
root.geometry("800x600")
root.config(bg="white")

# Labels
player_label = tk.Label(root, text="Player Move", font=("Times New Roman", 18), bg="white", fg="Black")
player_label.pack()
player_move_img = tk.Label(root, bg="white")
player_move_img.pack()

ai_label = tk.Label(root, text="AI Move", font=("Times New Roman", 18), bg="white", fg="Black")
ai_label.pack()
ai_move_img = tk.Label(root, bg="white")
ai_move_img.pack()

result_label = tk.Label(root, text="", font=("Times New Roman", 20, "bold"), bg="white", fg="Green")
result_label.pack(pady=10)

score_label = tk.Label(root, text="Player: 0 | AI: 0", font=("Times New Roman", 18), bg="white", fg="Black")
score_label.pack(pady=10)

exit_button = tk.Button(root, text="Exit Game", font=("Times New Roman", 14), bg="red", fg="white", command=root.quit)
exit_button.pack(pady=10)

# Load images
images = {
    "rock": Image.open("rock.jpg").resize((150, 150)),
    "paper": Image.open("paper.jpg").resize((150, 150)),
    "scissors": Image.open("scissors.jpg").resize((150, 150))
}

def classify_hand(hand_landmarks):
    if not hand_landmarks:
        return None

    landmarks = hand_landmarks.landmark
    fingers = []

    # Thumb
    fingers.append(1 if landmarks[4].x < landmarks[3].x else 0)

    # Other fingers
    for tip in [8, 12, 16, 20]:
        fingers.append(1 if landmarks[tip].y < landmarks[tip - 2].y else 0)

    if sum(fingers) == 0:
        return "rock"
    elif sum(fingers) == 5:
        return "paper"
    elif fingers[1] == 1 and fingers[2] == 1 and sum(fingers) == 2:
        return "scissors"
    return None
 #AI predicts move based on player's history
def ai_pick_move():
    total = sum(player_history.values())
    if total == 0:
        return random.choice(moves)

    likely_player = max(player_history, key=player_history.get)

    if likely_player == "rock":
        return "paper"
    elif likely_player == "paper":
        return "scissors"
    else:
        return "rock"

def update_score(player, ai):
    global player_score, ai_score
    if player == ai:
        return "Draw!"
    elif (player == "rock" and ai == "scissors") or \
         (player == "paper" and ai == "rock") or \
         (player == "scissors" and ai == "paper"):
        player_score += 1
        return "You Win!"
    else:
        ai_score += 1
        return "AI Wins!"

def show_move(label, move):
    img = ImageTk.PhotoImage(images[move])
    label.config(image=img)
    label.image = img

def reset_game():
    global player_score, ai_score, player_history, last_player_move, current_ai_move
    player_score = ai_score = 0
    player_history = {"rock": 0, "paper": 0, "scissors": 0}
    last_player_move = None
    current_ai_move = random.choice(moves)
    score_label.config(text="Player: 0 | AI: 0")
    result_label.config(text="")
    player_move_img.config(image="")
    ai_move_img.config(image="")

reset_btn = tk.Button(root, text="Reset Score", font=("Times New Roman", 14), bg="red", fg="white", command=reset_game)
reset_btn.pack(pady=20)

# Webcam Feed 
cap = cv2.VideoCapture(0)

def game_loop():
    global player_history, last_player_move, current_ai_move
    ret, frame = cap.read()
    if not ret:
        root.after(10, game_loop)
        return

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    player_move = None
    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            move = classify_hand(handLms)
            if move:
                player_move = move
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

    if player_move:
        # Detect NEW gesture
        if player_move != last_player_move:
            current_ai_move = ai_pick_move()
            player_history[player_move] += 1
            outcome = update_score(player_move, current_ai_move)

            # Update GUI
            show_move(player_move_img, player_move)
            show_move(ai_move_img, current_ai_move)
            result_label.config(text=outcome)
            score_label.config(text=f"Player: {player_score} | AI: {ai_score}")

        last_player_move = player_move  

    cv2.imshow("Webcam", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        cap.release()
        cv2.destroyAllWindows()
        root.destroy()
        return

    root.after(10, game_loop)

game_loop()
root.mainloop()
