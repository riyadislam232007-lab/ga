import random
import time
import os
import sys
from math import sqrt, atan2, degrees

class Ball:
    def __init__(self, number, x, y, color=None):
        self.number = number
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.pocketed = False
        self.colors = {
            0: "⚪",  # cue ball
            1: "🟡", 2: "🔵", 3: "🔴", 4: "🟣", 5: "🟠",
            6: "🟢", 7: "🟤", 8: "⚫", 9: "🟡", 10: "🔵",
            11: "🔴", 12: "🟣", 13: "🟠", 14: "🟢", 15: "🟤"
        }
        self.color = self.colors.get(number, "⚪")
        self.type = "stripes" if 9 <= number <= 15 else "solids" if 1 <= number <= 8 else "cue"

class PoolGame:
    def __init__(self, width=60, height=20):
        self.width = width
        self.height = height
        self.balls = []
        self.current_player = 1
        self.players = {1: "Player 1", 2: "Player 2"}
        self.player_scores = {1: 0, 2: 0}
        self.player_type = {1: None, 2: None}  # solids or stripes
        self.game_over = False
        self.turn_count = 0
        self.cue_ball = None
        self.setup_game()
    
    def setup_game(self):
        """বলগুলো সেট আপ করুন"""
        # টেবিলের সীমানা
        self.table = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # পকেট পজিশন (সরলীকৃত)
        self.pockets = [
            (2, 2), (2, self.width-3),
            (self.height//2, 2), (self.height//2, self.width-3),
            (self.height-3, 2), (self.height-3, self.width-3)
        ]
        
        # কিউ বল (সাদা বল)
        self.cue_ball = Ball(0, self.width//4, self.height//2)
        self.balls.append(self.cue_ball)
        
        # ট্রায়াঙ্গেল ফর্মেশন
        triangle_pos = [
            (self.height//2, self.width*3//4),
            (self.height//2 - 2, self.width*3//4 - 3),
            (self.height//2 - 2, self.width*3//4 + 3),
            (self.height//2 - 4, self.width*3//4 - 6),
            (self.height//2 - 4, self.width*3//4),
            (self.height//2 - 4, self.width*3//4 + 6),
            (self.height//2 - 6, self.width*3//4 - 9),
            (self.height//2 - 6, self.width*3//4 - 3),
            (self.height//2 - 6, self.width*3//4 + 3),
            (self.height//2 - 6, self.width*3//4 + 9)
        ]
        
        # 1-15 নম্বর বল বসানো
        ball_numbers = list(range(1, 16))
        random.shuffle(ball_numbers)
        
        for i, pos in enumerate(triangle_pos):
            if i < len(ball_numbers):
                ball = Ball(ball_numbers[i], pos[1], pos[0])
                self.balls.append(ball)
    
    def draw_table(self):
        """টেবিল আঁকুন"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("=" * (self.width + 4))
        print(f"🎯 POOL GAME | Player {self.current_player}'s Turn")
        print(f"Score: P1={self.player_scores[1]} | P2={self.player_scores[2]}")
        print("=" * (self.width + 4))
        
        # টেবিল বর্ডার
        table_display = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # বর্ডার আঁকা
        for y in range(self.height):
            for x in range(self.width):
                if y == 0 or y == self.height-1:
                    table_display[y][x] = '═'
                elif x == 0 or x == self.width-1:
                    table_display[y][x] = '║'
        
        # কর্নার
        table_display[0][0] = '╔'
        table_display[0][self.width-1] = '╗'
        table_display[self.height-1][0] = '╚'
        table_display[self.height-1][self.width-1] = '╝'
        
        # পকেট বসানো (সরলীকৃত)
        for pocket in self.pockets:
            y, x = pocket
            if 0 <= y < self.height and 0 <= x < self.width:
                table_display[y][x] = '○'
        
        # বল বসানো
        for ball in self.balls:
            if not ball.pocketed and 0 <= ball.y < self.height and 0 <= ball.x < self.width:
                table_display[int(ball.y)][int(ball.x)] = ball.color
        
        # টেবিল প্রিন্ট করা
        for row in table_display:
            print(' ' + ''.join(row))
        
        print("=" * (self.width + 4))
        
        # খেলোয়াড় তথ্য
        if self.player_type[1]:
            print(f"Player 1: {self.player_type[1].title()}")
        if self.player_type[2]:
            print(f"Player 2: {self.player_type[2].title()}")
    
    def shoot(self, angle, power):
        """গোলি মারুন"""
        # শুধুমাত্র কিউ বল না খেলে থাকলে মারতে পারবে
        if self.cue_ball.pocketed:
            print("Cue ball pocketed! Place it anywhere...")
            return False
        
        # পাওয়ার এবং অ্যাঙ্গেল থেকে ভেলোসিটি ক্যালকুলেট
        rad = angle * 3.14159 / 180
        self.cue_ball.vx = power * -1 * 0.5 * (1 if angle < 90 else -1)
        self.cue_ball.vy = power * 0.5
        
        # বলের চলন সিমুলেট
        self.simulate_physics()
        
        self.turn_count += 1
        return True
    
    def simulate_physics(self):
        """বলগুলোর ফিজিক্স সিমুলেট করুন"""
        moving = True
        iterations = 0
        
        while moving and iterations < 50:
            moving = False
            
            for ball in self.balls:
                if ball.pocketed:
                    continue
                
                # নতুন পজিশনে যাওয়া
                new_x = ball.x + ball.vx
                new_y = ball.y + ball.vy
                
                # বাউন্ডারি চেক
                if new_x <= 1 or new_x >= self.width-2:
                    ball.vx *= -0.8  # বাউন্স
                    new_x = ball.x
                if new_y <= 1 or new_y >= self.height-2:
                    ball.vy *= -0.8  # বাউন্স
                    new_y = ball.y
                
                # পকেটে যাওয়া চেক
                pocketed = False
                for pocket in self.pockets:
                    px, py = pocket[1], pocket[0]
                    dist = sqrt((new_x - px)**2 + (new_y - py)**2)
                    if dist < 3:  # পকেটের কাছাকাছি
                        ball.pocketed = True
                        pocketed = True
                        
                        # স্কোর আপডেট
                        if ball.number != 0:  # কিউ বল না হলে
                            if self.current_player == 1 and self.player_type[1] == ball.type:
                                self.player_scores[1] += 1
                            elif self.current_player == 2 and self.player_type[2] == ball.type:
                                self.player_scores[2] += 1
                            
                            # 8 নম্বর বল পকেট করা
                            if ball.number == 8:
                                if self.player_scores[self.current_player] == 7:
                                    self.game_over = True
                                    print(f"Player {self.current_player} wins!")
                                else:
                                    print(f"Player {self.current_player} loses! 8 ball pocketed early.")
                                    self.game_over = True
                        else:
                            # কিউ বল পকেট করা
                            print("Cue ball pocketed! Foul!")
                            self.switch_player()
                        
                        break
                
                if not pocketed:
                    ball.x = new_x
                    ball.y = new_y
                
                # ধীরে ধীরে গতি কমা
                ball.vx *= 0.95
                ball.vy *= 0.95
                
                if abs(ball.vx) > 0.01 or abs(ball.vy) > 0.01:
                    moving = True
            
            # কলিশন ডিটেকশন (সরলীকৃত)
            for i in range(len(self.balls)):
                for j in range(i+1, len(self.balls)):
                    b1 = self.balls[i]
                    b2 = self.balls[j]
                    
                    if b1.pocketed or b2.pocketed:
                        continue
                    
                    dist = sqrt((b1.x - b2.x)**2 + (b1.y - b2.y)**2)
                    if dist < 2:  # কলিশন
                        # সরলীকৃত কলিশন রেসপন্স
                        b1.vx, b2.vx = b2.vx * 0.8, b1.vx * 0.8
                        b1.vy, b2.vy = b2.vy * 0.8, b1.vy * 0.8
            
            iterations += 1
            time.sleep(0.05)
            self.draw_table()
        
        # খেলোয়াড় পরিবর্তন
        if not self.cue_ball.pocketed:
            self.switch_player()
    
    def switch_player(self):
        """খেলোয়াড় পরিবর্তন"""
        if self.current_player == 1:
            self.current_player = 2
        else:
            self.current_player = 1
        print(f"\nNow it's {self.players[self.current_player]}'s turn!")
        time.sleep(1)
    
    def place_cue_ball(self, x, y):
        """কিউ বল বসানো"""
        if 1 <= x < self.width-1 and 1 <= y < self.height-1:
            self.cue_ball.x = x
            self.cue_ball.y = y
            self.cue_ball.pocketed = False
            self.cue_ball.vx = 0
            self.cue_ball.vy = 0
            return True
        return False
    
    def show_help(self):
        """হেল্প মেনু দেখান"""
        print("\n" + "="*50)
        print("POOL GAME CONTROLS")
        print("="*50)
        print("1. Use POWER (1-10) and ANGLE (0-360) to shoot")
        print("2. Solids (1-7) vs Stripes (9-15)")
        print("3. 8 ball must be pocketed last to win")
        print("4. Pocket cue ball = foul, opponent's turn")
        print("5. First to pocket chooses solids or stripes")
        print("="*50)
    
    def run(self):
        """গেম রান করুন"""
        print("🎱 WELCOME TO TERMINAL POOL GAME!")
        print("First player to pocket a ball chooses type (solids/stripes)")
        
        input("\nPress Enter to start...")
        
        while not self.game_over:
            self.draw_table()
            
            # প্রথম বল পকেট করার পর টাইপ সিলেক্ট
            if self.turn_count > 0 and not self.player_type[1] and not self.player_type[2]:
                for ball in self.balls:
                    if ball.pocketed and ball.number in range(1, 8):
                        self.player_type[self.current_player] = "solids"
                        other = 2 if self.current_player == 1 else 1
                        self.player_type[other] = "stripes"
                        print(f"\nPlayer {self.current_player} gets SOLIDS!")
                        print(f"Player {other} gets STRIPES!")
                        time.sleep(2)
                        break
                    elif ball.pocketed and ball.number in range(9, 16):
                        self.player_type[self.current_player] = "stripes"
                        other = 2 if self.current_player == 1 else 1
                        self.player_type[other] = "solids"
                        print(f"\nPlayer {self.current_player} gets STRIPES!")
                        print(f"Player {other} gets SOLIDS!")
                        time.sleep(2)
                        break
            
            # কিউ বল পকেট করা থাকলে বসানোর অপশন
            if self.cue_ball.pocketed:
                print("\nCue ball pocketed! Place it:")
                try:
                    x = int(input(f"X position (2-{self.width-3}): "))
                    y = int(input(f"Y position (2-{self.height-3}): "))
                    if self.place_cue_ball(x, y):
                        print("Cue ball placed!")
                    else:
                        print("Invalid position!")
                        continue
                except:
                    print("Invalid input!")
                    continue
            
            print("\n1. Shoot")
            print("2. Show help")
            print("3. Exit")
            
            try:
                choice = input("\nSelect (1-3): ").strip()
                
                if choice == "1":
                    power = float(input("Power (1-10): "))
                    angle = float(input("Angle (0-360): "))
                    
                    if 1 <= power <= 10:
                        self.shoot(angle % 360, power)
                    else:
                        print("Power must be between 1 and 10!")
                        time.sleep(1)
                
                elif choice == "2":
                    self.show_help()
                    input("\nPress Enter to continue...")
                
                elif choice == "3":
                    print("Thanks for playing!")
                    break
                
                else:
                    print("Invalid choice!")
                    time.sleep(1)
            
            except KeyboardInterrupt:
                print("\nGame interrupted!")
                break
            except:
                print("Invalid input!")
                time.sleep(1)
        
        # গেম শেষ
        self.draw_table()
        print("\n" + "="*50)
        print("GAME OVER!")
        print(f"Final Score: Player 1 = {self.player_scores[1]}, Player 2 = {self.player_scores[2]}")
        print("="*50)

if __name__ == "__main__":
    # গেমের সাইজ
    WIDTH = 60
    HEIGHT = 20
    
    try:
        game = PoolGame(WIDTH, HEIGHT)
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame exited by user.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()