#!/usr/bin/env python3
"""
Lightweight Browser - Minimal Resource Browser
Designed for low-end systems (2GB RAM, 32-bit)
"""

import tkinter as tk
from tkinter import ttk
import webbrowser
import sys
import os

LIGHTWEIGHT_VERSION = "0.1.0-alpha"

class LightweightBrowser:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Lightweight Browser {LIGHTWEIGHT_VERSION}")
        self.root.geometry("1024x768")
        self.root.minsize(800, 600)
        
        # Minimal resource usage settings
        self.root.resizable(width=True, height=True)
        
        # Color scheme - light, minimal
        self.colors = {
            'bg': '#f5f5f5',
            'frame': '#ffffff',
            'text': '#212121',
            'accent': '#1a73e8',
            'accent_hover': '#1557b0'
        }
        
        self._setup_ui()
        self._setup_styles()
        
        # Load default page
        self.go_home()
    
    def _setup_styles(self):
        """Configure minimal resource styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Minimal frame styles
        style.configure('Light.TFrame', background=self.colors['bg'])
        style.configure('Card.TFrame', background=self.colors['frame'])
        
        # Minimal button styles
        style.configure('Go.TButton',
                       background=self.colors['accent'],
                       foreground='white',
                       font=('Segoe UI', 9))
        
        style.configure('Refresh.TButton',
                       background=self.colors['accent'],
                       foreground='white',
                       font=('Segoe UI', 9))
    
    def _setup_ui(self):
        """Setup UI - minimal frames, no heavy canvas"""
        # Main container
        main_frame = ttk.Frame(self.root, style='Card.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Toolbar
        toolbar = ttk.Frame(main_frame, style='Card.TFrame')
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        # URL bar
        self.url_var = tk.StringVar(value="https://duckduckgo.com")
        url_entry = ttk.Entry(toolbar, textvariable=self.url_var, width=50)
        url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        url_entry.bind("<Return>", lambda e: self._go_url())
        
        # Go button
        go_btn = ttk.Button(toolbar, text="Go", style='Go.TButton', command=self._go_url)
        go_btn.pack(side=tk.LEFT, padx=2)
        
        # Refresh button
        refresh_btn = ttk.Button(toolbar, text="↻", style='Refresh.TButton', command=self._refresh)
        refresh_btn.pack(side=tk.LEFT, padx=2)
        
        # Home button
        home_btn = ttk.Button(toolbar, text="🏠", width=3, command=self.go_home)
        home_btn.pack(side=tk.LEFT, padx=2)
        
        # Browser content area - lightweight frame
        self.browser_frame = ttk.Frame(main_frame, style='Card.TFrame')
        self.browser_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Use lightweight text display instead of heavy web view
        self._create_text_browser()
    
    def _create_text_browser(self):
        """Create minimal text-based browser area"""
        # For very low-end systems, use a text display area
        # In a real implementation, this would use a lightweight web view
        self.status_label = ttk.Label(self.browser_frame, 
                                                     text="Lightweight Browser - Enter URL and press Go",
                                                     foreground=self.colors['text'])
        self.status_label.pack(expand=True)
    
    def _go_url(self):
        """Navigate to URL - minimal processing"""
        url = self.url_var.get().strip()
        if not url:
            return
        
        # Add https:// if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        self.status_label.config(text=f"Loading: {url}...")
        try:
            webbrowser.open(url)
            # Note: webbrowser opens system default - very lightweight
            # For embedded web view, would need tkinterweb or similar
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)[:50]}")
    
    def _refresh(self):
        """Refresh current page"""
        self._go_url()
    
    def go_home(self):
        """Go to default homepage"""
        self.url_var.set("https://duckduckgo.com")
        self._go_url()


def main():
    """Main entry point - optimized for low resources"""
    root = tk.Tk()
    app = LightweightBrowser(root)
    root.mainloop()


if __name__ == "__main__":
    main()