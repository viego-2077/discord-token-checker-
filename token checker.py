import asyncio
import aiohttp
import os
import re
from colorama import Fore, Style, init

init(autoreset=True)

class DiscordCheckerPro:
    def __init__(self):
        self.valid_tokens = []
        self.verify_tokens = []
        self.file_path = ""
        self.total_count = 0
        self.checked_count = 0

    def clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def extract_token(self, text):
        match = re.search(r'[\w-]{24,28}\.[\w-]{6}\.[\w-]{25,110}', text)
        return match.group(0) if match else None

    async def check_token(self, session, token):
        url = "https://discord.com/api/v9/users/@me"
        headers = {"Authorization": token}
        
        try:
            async with session.get(url, headers=headers, timeout=10) as resp:
                self.checked_count += 1
                status = resp.status
                
                if status == 200:
                    user_data = await resp.json()
                    user_tag = f"{user_data['username']}#{user_data.get('discriminator', '0000')}"
                    print(f"{Fore.WHITE}[{self.checked_count}/{self.total_count}] {Fore.GREEN}✔ LIVE | {Fore.CYAN}{user_tag}")
                    self.valid_tokens.append(token)
                
                elif status == 403:
                    # Token vẫn còn trong hệ thống nhưng bị chặn truy cập (thường là Verify Phone)
                    print(f"{Fore.WHITE}[{self.checked_count}/{self.total_count}] {Fore.YELLOW}☎ Forbidden | {Fore.WHITE}{token[:30]}...")
                    self.verify_tokens.append(token)
                
                elif status == 401:
                    print(f"{Fore.WHITE}[{self.checked_count}/{self.total_count}] {Fore.RED}✘ DEAD")
                
                elif status == 429:
                    print(f"{Fore.WHITE}[{self.checked_count}/{self.total_count}] {Fore.LIGHTBLACK_EX}‼ RATELIMITED")
                    
        except:
            self.checked_count += 1
            print(f"{Fore.RED}CONNECTION ERROR")

    async def start(self):
        self.clear()
        print(f"{Fore.CYAN}{Style.BRIGHT}=== DISCORD TOKEN CHECKER ===\n")
        
        if not self.file_path:
            self.file_path = input(f"{Fore.WHITE}file token: ").strip('" ')

        if not os.path.exists(self.file_path):
            print(f"{Fore.RED}File không tồn tại!")
            self.file_path = ""
            return

        with open(self.file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            all_tokens = list(set([self.extract_token(l) for l in lines if self.extract_token(l)]))
        
        self.total_count = len(all_tokens)
        self.checked_count = 0
        self.valid_tokens = []
        self.verify_tokens = []

        print(f"{Fore.YELLOW}🚀 Đang kiểm tra {self.total_count} tokens...\n")

        connector = aiohttp.TCPConnector(limit=50) 
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [self.check_token(session, tk) for tk in all_tokens]
            await asyncio.gather(*tasks)

        await self.show_menu()

    async def show_menu(self):
        while True:
            dead_count = self.total_count - len(self.valid_tokens) - len(self.verify_tokens)
            print(f"\n{Fore.BLUE}{'='*55}")
            print(f"{Fore.GREEN}LIVE: {len(self.valid_tokens)} {Fore.WHITE}| {Fore.YELLOW}VERIFY: {len(self.verify_tokens)} {Fore.WHITE}| {Fore.RED}DEAD: {dead_count}")
            print(f"{Fore.WHITE}1: Check thêm")
            print(f"{Fore.WHITE}2: Xóa token dead")
            print(f"{Fore.WHITE}3: Thoát")
            print(f"{Fore.BLUE}{'='*55}")
            
            choice = input(f"{Fore.YELLOW}👉 Chọn chức năng: ").strip()

            if choice == '1':
                self.file_path = ""
                await self.start()
                break
            elif choice == '2':
                remaining_tokens = self.valid_tokens + self.verify_tokens
                with open(self.file_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(remaining_tokens))
                print(f"{Fore.GREEN}Đã loại bỏ {dead_count} token.")
                self.total_count = len(remaining_tokens)
            elif choice == '3':
                print(f"{Fore.CYAN}Cảm ơn bạn đã sử dụng!")
                exit()

if __name__ == "__main__":
    checker = DiscordCheckerPro()
    try:
        asyncio.run(checker.start())
    except KeyboardInterrupt:
        pass