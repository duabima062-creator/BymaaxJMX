
import os
import json
import threading
import urllib.request
import urllib.error

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle

SERVER_URL = "http://127.0.0.1:8080/v1/chat/completions"

SYSTEM_PROMPT = """
Kamu adalah Bymaax JMX, asisten AI pribadi.
Gunakan bahasa Indonesia yang natural.
Kamu ramah, cerdas, kreatif, dan logis.
Bantu pengguna dalam teknologi, pendidikan,
pemrograman, dan percakapan sehari-hari.
Jangan mengarang fakta.
Jika tidak tahu, katakan tidak tahu.
Berikan kode lengkap ketika diminta membuat program.
"""

class ChatBubble(BoxLayout):
    def __init__(self, message, is_user=False, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(12),
            spacing=dp(5),
            **kwargs
        )

        self.bind(minimum_height=self.setter("height"))

        color = (
            (0.29, 0.24, 0.70, 1)
            if is_user else
            (0.12, 0.15, 0.25, 1)
        )

        with self.canvas.before:
            Color(*color)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)]
            )

        self.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        title = "KAMU" if is_user else "BYMAAX JMX"

        self.add_widget(Label(
            text=title,
            color=(0.72, 0.72, 1, 1),
            font_size=dp(11),
            bold=True,
            size_hint_y=None,
            height=dp(20),
            halign="left",
            text_size=(None, None)
        ))

        self.add_widget(Label(
            text=message,
            color=(1, 1, 1, 1),
            font_size=dp(15),
            size_hint_y=None,
            halign="left",
            valign="top",
            text_size=(Window.width * 0.72, None)
        ))

        self.message_label = Label(
            text=message,
            color=(1, 1, 1, 1),
            font_size=dp(15),
            size_hint_y=None,
            halign="left",
            valign="top",
            text_size=(Window.width * 0.72, None)
        )

        self.add_widget(self.message_label)

        self.message_label.bind(
            texture_size=lambda widget, size:
            setattr(widget, "height", size[1])
        )

        self.message_label.texture_update()
        self.children[0].bind(
            texture_size=lambda widget, size:
            setattr(widget, "height", size[1])
        )

        self.children[0].texture_update()

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size


class BymaaxApp(App):

    def build(self):
        self.title = "Bymaax JMX"
        Window.clearcolor = (0.055, 0.065, 0.12, 1)

        self.history = []
        self.busy = False
        self.history_file = os.path.join(
            self.user_data_dir, "history.json"
        )

        self.load_history()

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        header = BoxLayout(
            size_hint_y=None,
            height=dp(65),
            spacing=dp(10)
        )

        title_box = BoxLayout(
            orientation="vertical"
        )

        title_box.add_widget(Label(
            text="[b]BYMAAX JMX[/b]",
            markup=True,
            font_size=dp(21),
            color=(0.75, 0.72, 1, 1),
            halign="left"
        ))

        title_box.add_widget(Label(
            text="PERSONAL AI • LOCAL ENGINE",
            font_size=dp(10),
            color=(0.65, 0.68, 0.80, 1),
            halign="left"
        ))

        header.add_widget(title_box)

        self.status = Label(
            text="● LOCAL",
            color=(0.3, 1, 0.6, 1),
            font_size=dp(12),
            size_hint_x=None,
            width=dp(85)
        )

        header.add_widget(self.status)
        root.add_widget(header)

        self.scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(3)
        )

        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(12),
            padding=[0, dp(8)]
        )

        self.chat.bind(
            minimum_height=self.chat.setter("height")
        )

        self.scroll.add_widget(self.chat)
        root.add_widget(self.scroll)

        if self.history:
            for item in self.history:
                self.add_bubble(
                    item["content"],
                    item["role"] == "user"
                )
        else:
            self.add_bubble(
                "Halo! Saya Bymaax JMX. "
                "Saya siap membantu kamu.",
                False
            )

        bottom = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        self.message = TextInput(
            hint_text="Tulis pesan...",
            multiline=False,
            font_size=dp(15),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.62, 0.72, 1),
            background_color=(0.13, 0.15, 0.24, 1),
            cursor_color=(0.7, 0.65, 1, 1),
            padding=[dp(12), dp(15)]
        )

        self.message.bind(
            on_text_validate=self.send_message
        )

        send = Button(
            text="➤",
            size_hint_x=None,
            width=dp(55),
            background_normal="",
            background_color=(0.39, 0.31, 0.85, 1),
            font_size=dp(23)
        )

        send.bind(on_release=self.send_message)

        bottom.add_widget(self.message)
        bottom.add_widget(send)
        root.add_widget(bottom)

        footer = Label(
            text="BYMAAX JMX • Powered by Qwen Local AI",
            size_hint_y=None,
            height=dp(20),
            font_size=dp(10),
            color=(0.55, 0.58, 0.7, 1)
        )

        root.add_widget(footer)

        return root

    def add_bubble(self, text, is_user):
        bubble = ChatBubble(text, is_user)
        self.chat.add_widget(bubble)

        Clock.schedule_once(
            lambda dt: setattr(
                self.scroll, "scroll_y", 0
            ), 0.1
        )

    def load_history(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.history_file, "r", encoding="utf-8") as f:
                self.history = json.load(f)[-30:]
        except (OSError, ValueError):
            self.history = []

    def save_history(self):
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(
                    self.history[-30:],
                    f,
                    ensure_ascii=False,
                    indent=2
                )
        except OSError:
            pass

    def send_message(self, *args):
        text = self.message.text.strip()

        if not text or self.busy:
            return

        self.message.text = ""
        self.add_bubble(text, True)

        self.history.append({
            "role": "user",
            "content": text
        })

        self.busy = True
        self.status.text = "● THINKING"
        self.status.color = (1, 0.8, 0.25, 1)

        threading.Thread(
            target=self.ask_ai,
            daemon=True
        ).start()

    def ask_ai(self):
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        messages.extend(self.history[-8:])

        payload = {
            "model": "local-model",
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 256,
            "stream": True
        }

        answer = ""

        try:
            data = json.dumps(payload).encode("utf-8")

            request = urllib.request.Request(
                SERVER_URL,
                data=data,
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=600
            ) as response:

                for line in response:
                    line = line.decode("utf-8").strip()

                    if not line.startswith("data: "):
                        continue

                    chunk = line[6:]

                    if chunk == "[DONE]":
                        break

                    result = json.loads(chunk)

                    content = result["choices"][0]["delta"].get(
                        "content", ""
                    )

                    if content:
                        answer += content

                        Clock.schedule_once(
                            lambda dt, a=answer:
                            self.update_stream(a)
                        )

            if not answer:
                raise Exception("AI tidak memberikan respons.")

            self.history.append({
                "role": "assistant",
                "content": answer
            })

            self.save_history()

            Clock.schedule_once(
                lambda dt: self.finish_stream(answer)
            )

        except Exception as error:
            Clock.schedule_once(
                lambda dt, e=str(error): self.show_error(e)
            )

    def update_stream(self, answer):
        if not hasattr(self, "stream_bubble") or self.stream_bubble is None:
            self.stream_bubble = ChatBubble("", False)
            self.chat.add_widget(self.stream_bubble)

        self.stream_bubble.message_label.text = answer
        self.stream_bubble.message_label.texture_update()

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0
        )

    def finish_stream(self, answer):
        if self.stream_bubble:
            self.stream_bubble.message_label.text = answer
            self.stream_bubble.message_label.texture_update()

        self.stream_bubble = None
        self.finish_request()


    def show_answer(self, answer):
        self.add_bubble(answer, False)
        self.finish_request()

    def show_error(self, error):
        self.add_bubble(
            "Tidak dapat terhubung ke AI lokal.\n"
            "Pastikan llama-server aktif di Termux.\n\n"
            + error[:250],
            False
        )
        self.finish_request()

    def finish_request(self):
        self.busy = False
        self.status.text = "● LOCAL"
        self.status.color = (0.3, 1, 0.6, 1)

    def on_stop(self):
        self.save_history()


if __name__ == "__main__":
    BymaaxApp().run()

