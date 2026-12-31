#!/usr/bin/env python3
import tkinter as tk
from tkinter import scrolledtext, messagebox
import requests
import sys
import os

USER_AGENT = "Lightweight-Text-Browser/1.0 (compatible; low-end-system)"
MAX_TEXT_LENGTH = 50000
TIMEOUT = 15

IS_WINDOWS = sys.platform.startswith('win')
IS_64BIT = sys.maxsize > 2**32
IS_ANDROID = os.environ.get('ANDROID_ROOT', False)


class TextModeBrowser:
    def __init__(self, root):
        self.root = root
        self.platform_info = self._detect_platform()
        self._config = self._get_config()
        self._setup_ui()

    def _detect_platform(self):
        info = {
            'name': 'Unknown',
            'is_64bit': IS_64BIT,
            'is_android': IS_ANDROID,
            'is_windows': IS_WINDOWS,
            'font_family': 'Consolas',
            'font_size': 9,
            'geometry': '600x400'
        }
        if IS_ANDROID:
            info['name'] = 'Android'
            info['font_family'] = 'Droid Sans'
            info['font_size'] = 11
            info['geometry'] = '1024x768'
        elif IS_WINDOWS and IS_64BIT:
            info['name'] = 'Windows 64-bit'
            info['font_family'] = 'Segoe UI'
            info['font_size'] = 10
            info['geometry'] = '800x600'
        elif IS_WINDOWS:
            info['name'] = 'Windows 32-bit'
            info['font_family'] = 'Consolas'
            info['font_size'] = 9
            info['geometry'] = '600x400'
        return info

    def _get_config(self):
        return {
            'name': self.platform_info['name'],
            'is_64bit': self.platform_info['is_64bit'],
            'is_android': self.platform_info['is_android'],
            'windows_32bit': IS_WINDOWS and not IS_64BIT,
            'windows_64bit': IS_WINDOWS and IS_64BIT,
        }

    def _setup_ui(self):
        main_frame = tk.Frame(self.root, bg='#f5f5f5', padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        url_frame = tk.Frame(main_frame, bg='#f5f5f5')
        url_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(url_frame, text='URL:', bg='#f5f5f5', font=('Segoe UI', 9)).pack(side=tk.LEFT)
        self.url_entry = tk.Entry(url_frame, width=55, font=(self.platform_info['font_family'], self.platform_info['font_size']))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        self.url_entry.insert(0, 'https://')
        self.url_entry.bind('<Return>', lambda e: self.load_page())

        tk.Button(url_frame, text='Go', command=self.load_page,
                  bg='#1a73e8', fg='white', font=('Segoe UI', 9, 'bold'),
                  cursor='hand2').pack(side=tk.RIGHT, padx=(5, 0))

        self.text_area = scrolledtext.ScrolledText(
            main_frame,
            bg='#fff',
            fg='#000',
            selectbackground='#1a73e8',
            selectforeground='white',
            font=(self.platform_info['font_family'], self.platform_info['font_size']),
            wrap=tk.WORD
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
        self.text_area.config(state='disabled')

        action_frame = tk.Frame(main_frame, bg='#f5f5f5')
        action_frame.pack(fill=tk.X, pady=5)

        tk.Button(action_frame, text='Очистить текст',
                  command=self._clear_text, bg='#e8e8e8', font=('Segoe UI', 8)).pack(side=tk.LEFT, padx=2)
        tk.Button(action_frame, text='Сохранить в файл',
                  command=self._save_text, bg='#e8e8e8', font=('Segoe UI', 8)).pack(side=tk.LEFT, padx=2)

    def _clear_text(self):
        self.text_area.config(state='normal')
        self.text_area.delete(1.0, tk.END)
        self.text_area.config(state='disabled')

    def _save_text(self):
        text = self.text_area.get(1.0, tk.END)
        if not text.strip():
            return
        try:
            filename = 'browser_text.txt'
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(text)
            messagebox.showinfo('Готово', f'Текст сохранен в {filename}')
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось сохранить: {e}')

    def load_page(self):
        url = self.url_entry.get().strip()
        if not url:
            return
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        self._set_status('Загрузка [%s]: %s...' % (self.config['name'], url))
        self.root.update()
        try:
            headers = {'User-Agent': USER_AGENT}
            resp = requests.get(url, headers=headers, timeout=TIMEOUT)
            resp.raise_for_status()
            text = self._extract_text(resp.text)
            self._display_text(text, url)
            self._set_status('Готово [%s] - %d симв.' % (self.config['name'], len(text)))
        except Exception as e:
            self._show_error('Ошибка [%s]:\n%s' % (self.config['name'], str(e)[:100]))

    def _extract_text(self, html):
        from html.parser import HTMLParser
        from html import unescape
        import re

        class TextExtractor(HTMLParser):
            def __init__(self):
                super().__init__()
                self.text_parts = []
                self._skip_tags = {'script', 'style', 'header', 'footer', 'nav', 'aside', 'img', 'source', 'video', 'audio', 'svg', 'map', 'area'}
                self._in_skip = False
                self._skip_depth = 0

            def handle_starttag(self, tag, attrs):
                if tag in self._skip_tags:
                    self._in_skip = True
                    self._skip_depth += 1

            def handle_endtag(self, tag):
                if tag in self._skip_tags:
                    self._skip_depth -= 1
                    if self._skip_depth == 0:
                        self._in_skip = False

            def handle_data(self, data):
                if not self._in_skip:
                    cleaned = ' '.join(data.split())
                    if cleaned:
                        self.text_parts.append(cleaned)

            def get_text(self):
                return ' '.join(self.text_parts)

        parser = TextExtractor()
        parser.feed(html)
        text = parser.get_text()
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n+', ' ', text)
        text = unescape(text).strip()
        if len(text) > MAX_TEXT_LENGTH:
            text = text[:MAX_TEXT_LENGTH] + '... [обрезано]'
        return text

    def _display_text(self, text, url):
        self.text_area.config(state='normal')
        self.text_area.delete(1.0, tk.END)
        if not text:
            self.text_area.insert(tk.END, 'Текст не извлечен.')
        else:
            self.text_area.insert(tk.END, '📍 ' + url + '\n\n')
            self.text_area.insert(tk.END, text)
        self.text_area.see(1.0)
        self.text_area.config(state='disabled')

    def _show_error(self, msg):
        self._clear_text()
        self.text_area.config(state='normal')
        self.text_area.insert(tk.END, '❌ Error:\n' + msg + '\n')
        self.text_area.config(state='disabled')
        self._set_status('Ошибка')

    def _set_status(self, msg):
        print('[STATUS] ' + msg)

    def run(self):
        self.root.mainloop()


def main():
    root = tk.Tk()
    platform_name = 'Text-Mode Browser'
    if IS_ANDROID:
        platform_name += ' (Android)'
    elif IS_WINDOWS and IS_64BIT:
        platform_name += ' (Windows 64-bit)'
    elif IS_WINDOWS:
        platform_name += ' (Windows 32-bit)'
    else:
        platform_name += ' (Linux)'
    root.title(platform_name)
    root.geometry(600, 400)
    app = TextModeBrowser(root)
    app.run()


if __name__ == '__main__':
    main()