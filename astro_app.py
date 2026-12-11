shweyaminaye-astro
myanmar-astrology
Repository navigation
Code
Issues
Pull requests
Agents
Actions
Projects
Wiki
Security and quality
Insights
Settings
Files
Go to file
t
T
.devcontainer
astro_app.py
requirements.txt
myanmar-astrology
/
astro_app.py
in
main

Edit

Preview
Indent mode

Spaces
Indent size

4
Line wrap mode

No wrap
Editing astro_app.py file contents
 

348
349
350
351
352
353
354
355
356
357
358
359
360
361
362
363
364
365
366
367
368
369
370
371
372
373
374
375
376
377
378
379
380
381
382
383
384
385
386
387
388
389
390
391
392
393
394
395
396
397
398
399
400
401
402
403
404
405
406
407
408
409
410
411
412
413
414
415
416
417
418
419
420
421
422
        import streamlit.components.v1 as components

        # house_list ထဲမှ လဂ်နှင့် ဂြိုဟ်တည်နေရာများကို လေးထောင့်ဇာတာခွင်အတွက် စုစည်းခြင်း
        zodiac_list = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
        box_items = {z: [] for z in zodiac_list}
        
        planet_short = {
            "လဂ်": "လဂ်", "တနင်္ဂနွေ": "၁", "တနင်္လာ": "၂", "အင်္ဂါ": "၃",
            "ဗုဒ္ဓဟူး": "၄", "ကြာသပတေး": "၅", "သောကြာ": "၆",
            "စနေ": "၀", "ရာဟု": "၈", "ကိတ်": "၉"
        }

        for row in house_list:
            row_vals = [str(v) for v in row.values()]
            row_text = " ".join(row_vals)
            
            # ဂြိုဟ်အမည် ရှာဖွေခြင်း
            lbl = ""
            for k, v in planet_short.items():
                if k in row_text:
                    lbl = v
                    break
            
            # ရာသီအမည် ရှာဖွေခြင်း
            found_z = ""
            for z in zodiac_list:
                if z in row_text:
                    found_z = z
                    break
            
            # ဒီဂရီ ဂဏန်း ရှာဖွေခြင်း
            deg_str = ""
            for v in row_vals:
                if "°" in v:
                    deg_str = v.split("°")[0].strip().split()[-1] + "°"
                    break
                    
            if found_z and lbl:
                if lbl == "လဂ်":
                    box_items[found_z].insert(0, f"<span style='color:#d32f2f; font-weight:bold;'>လဂ် {deg_str}</span>")
                else:
                    box_items[found_z].append(f"{lbl} ({deg_str})")

        def get_txt(z):
            return "<br>".join(box_items[z])

        html_code = f"""
        <div style="display:flex; justify-content:center; margin:5px 0 15px 0; font-family:sans-serif;">
          <svg width="340" height="340" viewBox="0 0 360 360" style="background:#fffdf7; border:2px solid #d4af37; border-radius:6px;">
            <line x1="120" y1="0" x2="120" y2="360" stroke="#d4af37" stroke-width="2"/>
            <line x1="240" y1="0" x2="240" y2="360" stroke="#d4af37" stroke-width="2"/>
            <line x1="0" y1="120" x2="360" y2="120" stroke="#d4af37" stroke-width="2"/>
            <line x1="0" y1="240" x2="360" y2="240" stroke="#d4af37" stroke-width="2"/>
            
            <line x1="0" y1="0" x2="120" y2="120" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="360" y1="0" x2="240" y2="120" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="0" y1="360" x2="120" y2="240" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="360" y1="360" x2="240" y2="240" stroke="#4caf50" stroke-width="1.5"/>

            <text x="180" y="175" text-anchor="middle" font-size="16" font-weight="bold" fill="#8d6e63">ရာသီစက်</text>
            <text x="180" y="198" text-anchor="middle" font-size="12" fill="#a1887f">(Rasi Chart)</text>

            <foreignObject x="122" y="4" width="116" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မိဿ</b><br>{get_txt("မိဿ")}</div>
            </foreignObject>
            <foreignObject x="35" y="2" width="82" height="75">
              <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ပြိဿ</b><br>{get_txt("ပြိဿ")}</div>
            </foreignObject>
            <foreignObject x="4" y="38" width="78" height="80">
              <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မေထုန်</b><br>{get_txt("မေထုန်")}</div>
            </foreignObject>
            <foreignObject x="4" y="124" width="112" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကရကဋ်</b><br>{get_txt("ကရကဋ်")}</div>
            </foreignObject>
            <foreignObject x="4" y="242" width="78" height="80">
        st.dataframe(df_houses, use_container_width=True, hide_index=True)
Use Control + Shift + m to toggle the tab key moving focus. Alternatively, use esc then tab to move to the next interactive element on the page.
