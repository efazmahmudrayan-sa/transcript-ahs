# উর্দু শেখার মাস্টার বই

- `Urdu-Master-Book.pdf` – পড়া ও ছাপার জন্য
- `Urdu-Master-Book.docx` – সম্পাদনার জন্য (ফন্ট ফাইলের ভেতরেই যুক্ত)

বইয়ের লেখা `src/book1.txt` থেকে `src/book4.txt`-এ। বদলানোর পরে `src` ফোল্ডারে চালান:

    python3 check.py   # উর্দু বানান ও উচ্চারণের মিল যাচাই
    python3 build.py   # DOCX ও PDF তৈরি (python-docx, pypdf, LibreOffice লাগে; src/fonts-এর ফন্ট ইনস্টল থাকতে হবে)

ফন্ট: Noto Nastaliq Urdu ও Noto Serif Bengali (SIL Open Font License)।
