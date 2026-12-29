import json
import os
import re
import datetime

def generate():
    print("Starting Enhanced pSEO Generation...")
    
    # Ensure explore directory exists
    os.makedirs('explore', exist_ok=True)
    
    # Load data
    with open('data/locations.json', 'r', encoding='utf-8') as f:
        locations = json.load(f)
        
    loc_by_slug = {loc['slug']: loc for loc in locations}
        
    # Load template
    with open('pseo_template.html', 'r', encoding='utf-8') as f:
        template = f.read()
        
    # Find latest CSS file
    css_files = [f for f in os.listdir('.') if f.startswith('styles-') and f.endswith('.css')]
    css_file = css_files[0] if css_files else "styles-v1787671426.css"
    
    today = datetime.date.today().isoformat()
    
    # 1. Generate individual pSEO pages
    print(f"Generating {len(locations)} pSEO destination pages...")
    for loc in locations:
        page_content = template
        
        # Build highlights HTML
        highlights_html = "\n".join([f"<li>{h}</li>" for h in loc.get('highlights', [])])

        # Build rich detailed description HTML (supports **bold** inline markers)
        paragraphs = loc.get('detailed_description', [])
        if not paragraphs:
            paragraphs = [loc['intro_text']]
        desc_parts = []
        for para in paragraphs:
            safe_para = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', para)
            desc_parts.append(f'<p style="margin-bottom: 1.1rem;">{safe_para}</p>')
        detailed_description_html = "\n".join(desc_parts)

        # Build unique FAQs HTML + JSON-LD
        faqs = loc.get('faqs', [])
        if not faqs:
            faqs = [{"q": loc.get('faq_question', f"How far is Cool-Cat from {loc['landmark']}?"),
                     "a": loc.get('faq_answer', f"{loc['landmark']} is located approximately {loc['distance_km']} from Cool-Cat in Strand.")}]
        faqs_html_parts = []
        faq_schema_items = []
        for item in faqs:
            q = item['q']
            a = item['a']
            faqs_html_parts.append(
                f'<div style="margin-bottom: 1rem;">'
                f'<h4 style="font-size: 1.05rem; color: var(--sapphire-blue); margin-bottom: 0.3rem;">{q}</h4>'
                f'<p style="color: var(--text-dark); line-height: 1.6; margin: 0;">{a}</p>'
                f'</div>'
            )
            faq_schema_items.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a}
            })
        faqs_html = "\n".join(faqs_html_parts)
        faq_schema_json = json.dumps(faq_schema_items, ensure_ascii=False)

        meta_desc = loc.get('meta_description', loc['intro_text'])
        meta_desc_json = meta_desc.replace('\\', '\\\\').replace('"', '\\"')
        local_guide_heading = loc.get('local_guide_heading', f"Visiting {loc['landmark']} from Strand")
        
        # Build related cards HTML
        related_cards = []
        for rel_slug in loc.get('related_slugs', []):
            if rel_slug in loc_by_slug:
                rel = loc_by_slug[rel_slug]
                related_cards.append(f"""
                    <a href="/explore/{rel['slug']}" class="related-card">
                        <span style="font-size: 0.78rem; font-weight: 700; color: var(--orange); text-transform: uppercase;">{rel.get('category', 'Attraction')}</span>
                        <h4 style="margin: 0.3rem 0; font-size: 0.98rem; color: var(--sapphire-blue-dark);">{rel['landmark']}</h4>
                        <p style="font-size: 0.85rem; color: var(--text-light); margin: 0;">{rel['distance_km']} away ({rel['driving_time']})</p>
                    </a>
                """)
        related_html = "".join(related_cards)
        
        # Replace placeholders
        page_content = page_content.replace('{{slug}}', loc['slug'])
        page_content = page_content.replace('{{title}}', loc['title'])
        page_content = page_content.replace('{{landmark}}', loc['landmark'])
        page_content = page_content.replace('{{category}}', loc.get('category', 'Attractions & Leisure'))
        page_content = page_content.replace('{{distance_km}}', loc['distance_km'])
        page_content = page_content.replace('{{driving_time}}', loc['driving_time'])
        page_content = page_content.replace('{{route_directions}}', loc.get('route_directions', 'Conveniently accessible from Cool-Cat in Strand.'))
        page_content = page_content.replace('{{travel_tip}}', loc['travel_tip'])
        page_content = page_content.replace('{{intro_text}}', loc['intro_text'])
        page_content = page_content.replace('{{meta_description}}', meta_desc)
        page_content = page_content.replace('{{meta_description_json}}', meta_desc_json)
        page_content = page_content.replace('{{local_guide_heading}}', local_guide_heading)
        page_content = page_content.replace('{{detailed_description_html}}', detailed_description_html)
        page_content = page_content.replace('{{faqs_html}}', faqs_html)
        page_content = page_content.replace('{{faq_schema_json}}', faq_schema_json)
        page_content = page_content.replace('{{highlights_html}}', highlights_html)
        page_content = page_content.replace('{{recommended_room}}', loc.get('recommended_room', 'King Arthur Room or Deluxe Suite'))
        page_content = page_content.replace('{{best_for}}', loc.get('best_for', 'Holidaymakers, weekend travelers, and exploring False Bay'))
        page_content = page_content.replace('{{faq_question}}', loc.get('faq_question', f"How far is Cool-Cat from {loc['landmark']}?"))
        page_content = page_content.replace('{{faq_answer}}', loc.get('faq_answer', f"{loc['landmark']} is located approximately {loc['distance_km']} from Cool-Cat in Strand."))
        page_content = page_content.replace('{{related_html}}', related_html)
        raw_img = loc.get('image_url', '../1. Ocean.jpg')
        if raw_img.startswith('http://') or raw_img.startswith('https://'):
            og_image_url = raw_img
        else:
            clean_img = raw_img.lstrip('./').replace(' ', '%20')
            og_image_url = f"https://cool-cat.co.za/{clean_img}"

        page_content = page_content.replace('{{image_url}}', raw_img)
        page_content = page_content.replace('{{og_image_url}}', og_image_url)
        page_content = page_content.replace('{{image_alt}}', loc.get('image_alt', f"{loc['landmark']} – near Cool-Cat Strand B&B"))
        
        # Update CSS path
        page_content = re.sub(r'href="\.\./styles-[^"]+\.css"', f'href="../{css_file}"', page_content)
        
        # Save file
        output_path = os.path.join('explore', f"{loc['slug']}.html")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(page_content)
            
    # 2. Generate explore.html (Categorized Directory Page)
    print("Generating categorized explore.html directory...")
    
    # Group by category
    categories = [
        ("Beaches & Coastal", "🏖️"),
        ("Wine & Dine", "🍷"),
        ("Nature & Hiking", "🥾"),
        ("Golf Courses", "⛳"),
        ("Adventure Sports", "🏄"),
        ("Family & Wildlife", "🐾"),
        ("Shopping & Essentials", "🛍️"),
        ("Medical Facilities", "🏥")
    ]
    
    cat_sections_html = ""
    for cat_name, icon in categories:
        cat_locs = [l for l in locations if l.get('category') == cat_name]
        if not cat_locs:
            continue
            
        cards_html = ""
        for loc in cat_locs:
            cards_html += f"""
                <a href="/explore/{loc['slug']}" class="location-card">
                    <span style="font-size: 0.78rem; font-weight: 700; color: var(--orange); text-transform: uppercase;">{cat_name}</span>
                    <h3 style="margin: 0.4rem 0 0.3rem; font-size: 1.15rem; color: var(--sapphire-blue-dark);">{loc['landmark']}</h3>
                    <p style="color: var(--text-light); font-size: 0.88rem; margin-bottom: 0.5rem;">{loc['distance_km']} away &bull; {loc['driving_time']}</p>
                    <p style="color: #334155; font-size: 0.88rem; line-height: 1.5; margin-bottom: 0.6rem;">{loc.get('meta_description', loc['intro_text'])}</p>
                    <p style="color: var(--sapphire-blue); font-size: 0.9rem; font-weight: 600; margin-bottom: 0;">Read Local Guide →</p>
                </a>
            """
            
        cat_sections_html += f"""
            <div class="explore-cat-section" style="margin-bottom: 2.5rem;">
                <h2 style="font-size: 1.6rem; color: var(--sapphire-blue-dark); margin-bottom: 1.2rem; display: flex; align-items: center; gap: 0.6rem; border-bottom: 2px solid #E2E8F0; padding-bottom: 0.5rem;">
                    <span>{icon}</span> {cat_name}
                </h2>
                <div class="grid-3">
                    {cards_html}
                </div>
            </div>
        """

    explore_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-7CESREJJ0T"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());

      gtag('config', 'G-7CESREJJ0T');
    </script>

    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Explore Nearby Attractions, Wine &amp; Beaches | Cool-Cat Strand</title>
    <meta name="description" content="Discover 30 top destinations, beaches, golf courses, award-winning wine estates, hiking trails, and medical centers near Cool-Cat B&amp;B in Strand, Western Cape.">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <link rel="canonical" href="https://cool-cat.co.za/explore">

    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
    <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="192x192" href="/android-chrome-192x192.png">
    <link rel="manifest" href="/site.webmanifest">
    <meta name="apple-mobile-web-app-title" content="Cool-Cat">

    <!-- Geo Meta Tags -->
    <meta name="geo.region" content="ZA-WC">
    <meta name="geo.placename" content="Strand">
    <meta name="geo.position" content="-34.1167;18.8282">
    <meta name="ICBM" content="-34.1167, 18.8282">

    <!-- Open Graph / Facebook -->
    <meta property="og:site_name" content="Cool-Cat">
    <meta property="og:title" content="Explore Nearby Attractions, Wine &amp; Beaches | Cool-Cat Strand">
    <meta property="og:description" content="Explore top destinations, attractions, golf courses, beaches, and wine estates near Cool-Cat in Strand, Western Cape.">
    <meta property="og:image" content="https://cool-cat.co.za/Cool%20Cat%20Banner.jpg">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="Cool-Cat Strand">
    <meta property="og:url" content="https://cool-cat.co.za/explore">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="en_ZA">

    <!-- Twitter Cards -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="Explore Nearby Attractions, Wine &amp; Beaches | Cool-Cat Strand">
    <meta name="twitter:description" content="Explore top destinations near Cool-Cat in Strand, Western Cape, South Africa.">
    <meta name="twitter:image" content="https://cool-cat.co.za/Cool%20Cat%20Banner.jpg">

    <!-- JSON-LD: CollectionPage + BreadcrumbList -->
    <script type="application/ld+json">
    {{
      "@context": "https://schema.org",
      "@graph": [
        {{
          "@type": "CollectionPage",
          "@id": "https://cool-cat.co.za/explore",
          "name": "Explore Nearby | Cool-Cat Strand",
          "description": "A curated directory of 30 top attractions, beaches, golf courses, hospitals, and wine estates near Cool-Cat in Strand, Western Cape.",
          "url": "https://cool-cat.co.za/explore",
          "publisher": {{
            "@type": "Organization",
            "@id": "https://cool-cat.co.za/#organization",
            "name": "Cool-Cat Holiday Accommodation",
            "url": "https://cool-cat.co.za/",
            "logo": "https://cool-cat.co.za/Logo.png"
          }}
        }},
        {{
          "@type": "BreadcrumbList",
          "itemListElement": [
            {{
              "@type": "ListItem",
              "position": 1,
              "name": "Home",
              "item": "https://cool-cat.co.za/"
            }},
            {{
              "@type": "ListItem",
              "position": 2,
              "name": "Explore Nearby",
              "item": "https://cool-cat.co.za/explore"
            }}
          ]
        }}
      ]
    }}
    </script>

    <link rel="stylesheet" href="{css_file}">
    <style>
        .page-header {{
            background: linear-gradient(rgba(10, 58, 133, 0.65), rgba(15, 82, 186, 0.75)), url('2. Ocean.jpg') center/cover;
            padding: 11rem 1.5rem 2.4rem;
            text-align: center;
            color: white;
            margin-bottom: 0.4rem;
        }}
        .grid-3 {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1.5rem;
        }}
        .location-card {{
            background: var(--white);
            padding: 1.5rem;
            border-radius: 14px;
            box-shadow: var(--shadow-sm);
            border-left: 4px solid var(--orange);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            text-decoration: none;
            display: block;
        }}
        .location-card:hover {{
            transform: translateY(-4px);
            box-shadow: var(--shadow-md);
        }}
    </style>
</head>
<body>
    <header id="navbar">
        <div class="container nav-container">
            <div class="logo-header-row">
                <a href="/" class="logo-wrapper">
                    <img src="Logo.png" alt="Cool Cat Logo" class="logo-img">
                    <span class="logo-text">COOL CAT HOLIDAY ACCOMMODATION</span>
                </a>
                <a href="/admin" class="btn-nav-admin" id="adminHeaderBtn" style="display: none;">ADMIN</a>
            </div>
            <nav>
                <div class="mobile-menu-btn" onclick="toggleMenu()">☰</div>
                <ul class="nav-links" id="navLinks">
                    <li><a href="/">Home</a></li>
                    <li><a href="/rooms">Accommodation</a></li>
                    <li><a href="/entertainment">Entertainment</a></li>
                    <li><a href="/guide">Guest Guide</a></li>
                    <li><a href="/faq">FAQ &amp; Policies</a></li>
                    
                    <li><a href="/book" class="btn btn-primary" style="padding: 0.5rem 1.5rem; color: white;">Book Now</a></li>
                    <li><button id="reviewsBtn" class="nav-reviews-btn">Reviews</button></li>
                </ul>
            </nav>
        </div>
    </header>

    <div class="page-header">
        <div class="container">
            <h1 style="color: white; font-size: clamp(2rem, 8vw, 3rem); word-break: break-word;">Explore the Western Cape</h1>
            <p style="font-size: 1.2rem; max-width: 650px; margin: 0 auto; line-height: 1.6;">Discover 30 top destinations, beaches, nature reserves, wine estates, and attractions around Cool-Cat in Strand.</p>
        </div>
    </div>

    <section class="section" style="padding-top: 0; padding-bottom: 0.5rem;">
        <div class="container">
            <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 1.4rem 1.8rem; margin: 1.2rem auto 1.4rem; max-width: 960px; line-height: 1.75; color: #334155;">
                <p style="margin: 0;"><strong>Why Strand works as a base for the Western Cape:</strong> Cool-Cat sits on the eastern edge of False Bay, under 250m from Strand's sandy shoreline, yet within 15 to 30 minutes of Somerset West, Gordon's Bay, the cliffside R44 Clarence Drive, Stellenbosch wine estates, three championship golf courses, and Cape Town International Airport. Each guide below includes honest driving times, local tips, and seasonal advice to help you plan your stay.</p>
            </div>
            <!-- Local Page Live Search Bar -->
            <div style="display: flex; justify-content: center; margin: 0.5rem 0 1.8rem 0;">
                <div style="width: 100%; max-width: 480px; position: relative; display: flex; align-items: center;">
                    <span style="position: absolute; left: 14px; color: #64748B; font-size: 1rem; pointer-events: none;">🔍</span>
                    <input type="text" id="exploreSearchInput" placeholder="Search 30 destinations, beaches, wine, golf, hiking..." oninput="handleExploreSearch()" style="width: 100%; padding: 0.65rem 2.2rem 0.65rem 2.5rem; border: 1.5px solid #BFDBFE; border-radius: 30px; font-size: 0.95rem; outline: none; transition: all 0.2s ease; background: #DBEAFE; color: var(--sapphire-blue-dark); box-shadow: 0 2px 8px rgba(0,0,0,0.04);" onfocus="this.style.background='white'; this.style.borderColor='var(--sapphire-blue)'; this.style.boxShadow='0 0 0 3px rgba(15, 82, 186, 0.15)';" onblur="this.style.background=this.value ? 'white' : '#DBEAFE'; this.style.borderColor=this.value ? 'var(--sapphire-blue)' : '#BFDBFE'; this.style.boxShadow='none';">
                    <button type="button" id="clearExploreSearchBtn" onclick="clearExploreSearch()" style="position: absolute; right: 12px; background: none; border: none; color: #94A3B8; cursor: pointer; font-size: 1.1rem; display: none; padding: 0; line-height: 1;">✕</button>
                </div>
            </div>

            <!-- Search Results Feedback Banner -->
            <div id="exploreSearchBanner" style="display: none; background: #EEF2FF; border: 1px solid #C7D2FE; border-radius: 10px; padding: 0.7rem 1.2rem; margin-bottom: 1.5rem; justify-content: space-between; align-items: center; font-size: 0.92rem; color: var(--sapphire-blue-dark);">
                <span>Showing <strong id="exploreMatchCount">0</strong> of 30 destinations matching "<span id="exploreTermDisplay"></span>"</span>
                <button onclick="clearExploreSearch()" style="background: none; border: none; color: #EF4444; font-weight: 700; cursor: pointer; text-decoration: underline;">✕ Clear Search</button>
            </div>

            <!-- No results container -->
            <div id="noExploreResults" style="display: none; text-align: center; background: white; border: 1px solid #E2E8F0; border-radius: 14px; padding: 2.5rem 1.5rem; margin-bottom: 2rem;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔍</div>
                <h3 style="color: var(--sapphire-blue-dark); margin-bottom: 0.5rem;">No destinations found</h3>
                <p style="color: #64748B; max-width: 450px; margin: 0 auto 1.2rem;">We couldn't find any of our 30 destinations matching "<span id="noResultsTerm"></span>".</p>
                <button onclick="clearExploreSearch()" class="btn btn-primary" style="padding: 0.5rem 1.5rem; font-size: 0.9rem;">View All 30 Destinations</button>
            </div>

            {cat_sections_html}
        </div>
    </section>
    
    <footer>
        <div class="container">
            <div class="footer-grid">
                <div class="footer-col">
                    <h3>Cool Cat Holiday Accommodation</h3>
                    <p>Your premium holiday accommodation in the beautiful coastal town of Strand, Western Cape, South Africa.</p>
                </div>
                <div class="footer-col">
                    <h3>Contact Us</h3>
                    <ul>
                        <li>📱 <span class="footer-contact-info">072 889 4840 (Enquiries)</span></li>
                        <li>💬 <a href="https://wa.me/27728894840" target="_blank">WhatsApp Us</a></li>
                        <li>✉️ <a href="#" onclick="openEmail('bookings@cool-cat.co.za','Booking Inquiry');return false;"><!--email_off-->bookings@cool-cat.co.za<!--/email_off--></a></li>
                        <li>✉️ <a href="#" onclick="openEmail('corrie@cool-cat.co.za','General Inquiry');return false;"><!--email_off-->corrie@cool-cat.co.za<!--/email_off--></a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h3>Quick Links</h3>
                    <ul>
                        <li><a href="/rooms">Our Rooms</a></li>
                        <li><a href="/entertainment">Entertainment</a></li>
                        <li><a href="/guide">Guest Guide &amp; Menus</a></li>
                        <li><a href="/explore">Explore Nearby</a></li>
                        <li><a href="/book">Booking Calendar</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h3>Legal &amp; Policies</h3>
                    <ul>
                        <li><a href="/terms">Terms &amp; Conditions</a></li>
                        <li><a href="/privacy">Privacy Policy</a></li>
                        <li><a href="/faq">FAQ &amp; House Rules</a></li>
                        <li><a href="https://www.facebook.com/people/COOL-CAT-BB/61592448388185/" target="_blank">Facebook</a></li>
                    </ul>
                </div>
            </div>
            <div class="footer-bottom" style="line-height: 1.7; font-size: 0.82rem; color: #cbd5e1;">
                <div>&copy; 2026 Cool Cat Holiday Accommodation (Pty) Ltd (Reg. No. 2026/626178/07). All rights reserved. &bull; Strand, Western Cape, 7140, South Africa</div>
                <div style="font-size: 0.76rem; color: #cbd5e1; margin-top: 0.4rem;">
                    <strong>ECT Act Compliance:</strong> CIPC Reg. 9463921745 &bull; Reg. No. 2026/626178/07 &bull; Physical Location: Strand, Western Cape, 7140 &bull; 
                    <strong>POPIA Notice:</strong> Guest personal and booking data is processed in strict compliance with the South African Protection of Personal Information Act (POPIA) and never shared with third parties.
                </div>
            </div>
        </div>
    </footer>

<!-- Guest Reviews Modal (Personal Host Note & Review Invitation + Direct Google CTA) -->
<div id="reviewsModal" class="modal-overlay">
  <div class="modal-card">
    <button id="closeModalBtn" class="modal-close-btn" aria-label="Close modal">&times;</button>
    
    <div class="modal-header-content">
      <h2>Guest Reviews &amp; Ratings</h2>
      <p>Cool Cat Holiday Accommodation &bull; Strand, South Africa</p>
      <div class="stars-badge">
        <span>★★★★★</span>
        <span style="color: #334155; font-size: 0.88rem; font-weight: 600;">(Rate &amp; Review on Google)</span>
      </div>
    </div>

    <div class="modal-body-content">
      <div class="reviews-cta-row">
        <a href="https://g.page/r/CeLXe6MDyWarEBM/review" target="_blank" rel="noopener" class="google-btn">
          <svg width="18" height="18" viewBox="0 0 24 24" style="margin-right:8px; vertical-align:middle;">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
            <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
            <path fill="#FBBC05" d="M5.84 14.1c-.22-.66-.35-1.36-.35-2.1s.13-1.44.35-2.1V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.62z"/>
            <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
          </svg>
          Write a Review on Google
        </a>
      </div>

      <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 1.25rem 1.4rem; line-height: 1.6; color: #334155; font-size: 0.93rem; text-align: left;">
        <h3 style="font-size: 1.05rem; color: var(--sapphire-blue-dark); margin-bottom: 0.6rem; font-family: var(--font-heading); display: flex; align-items: center; gap: 0.4rem;">
          🐾 We Value Your Feedback!
        </h3>
        <p style="margin-bottom: 0.85rem; color: #334155; font-style: italic;">
          &ldquo;At Cool Cat Holiday Accommodation, our goal is to give every guest a peaceful, comfortable, and unforgettable beachside getaway in Strand. Whether you stayed for a weekend escape, a work trip, or a relaxing holiday, your experience means everything to us.&rdquo;
        </p>
        <p style="margin-bottom: 0.85rem;">
          <strong>Why your review matters:</strong><br>
          As an independent holiday accommodation, honest reviews from our valued guests help fellow travelers find their perfect stay and help us continue improving our hospitality.
        </p>
        <div style="background: #FFFFFF; border-left: 3px solid var(--orange); border-radius: 6px; padding: 0.8rem 1rem; margin-bottom: 0.85rem;">
          <strong style="color: var(--sapphire-blue-dark); font-size: 0.88rem; display: block; margin-bottom: 0.35rem;">💡 Ideas to mention in your review:</strong>
          <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.86rem; color: #334155; line-height: 1.55;">
            <li>🏖️ Proximity to Strand Beach (just 250m away)</li>
            <li>🛏️ Cleanliness, room comfort &amp; relaxation lounges</li>
            <li>☕ Complimentary refreshments, high-speed Wi-Fi &amp; amenities</li>
            <li>🤝 Host communication &amp; overall experience</li>
          </ul>
        </div>
        <p style="margin: 0; font-size: 0.88rem; color: #334155; text-align: center;">
          💬 <em>Thank you for staying with us &ndash; we appreciate you taking 60 seconds to share your experience on Google!</em>
        </p>
      </div>
    </div>
  </div>
</div>

    <script>
        (function() {{
            try {{
                if (localStorage.getItem('coolcat_admin_logged_in') === 'true' || 
                    sessionStorage.getItem('coolcat_admin_logged_in') === 'true' ||
                    localStorage.getItem('coolcat_admin_session') === '1' ||
                    sessionStorage.getItem('coolcat_admin_session') === '1') {{
                    var btn = document.getElementById('adminHeaderBtn');
                    if (btn) btn.style.display = 'inline-flex';
                }}
            }} catch(e) {{}}

            function initReviewsModal() {{
                var modal = document.getElementById('reviewsModal');
                var closeBtn = document.getElementById('closeModalBtn');
                if (!modal) return;

                document.querySelectorAll('#reviewsBtn, .nav-reviews-btn, [data-open-reviews]').forEach(function(btn) {{
                    btn.addEventListener('click', function(e) {{
                        e.preventDefault();
                        modal.style.display = 'flex';
                        document.body.style.overflow = 'hidden';
                    }});
                }});

                function closeModal() {{
                    modal.style.display = 'none';
                    document.body.style.overflow = '';
                }}

                if (closeBtn) {{
                    closeBtn.addEventListener('click', function(e) {{
                        e.preventDefault();
                        closeModal();
                    }});
                }}

                modal.addEventListener('click', function(e) {{
                    if (e.target === modal) {{
                        closeModal();
                    }}
                }});

                document.addEventListener('keydown', function(e) {{
                    if (e.key === 'Escape' && modal.style.display === 'flex') {{
                        closeModal();
                    }}
                }});
            }}

            if (document.readyState === 'loading') {{
                document.addEventListener('DOMContentLoaded', initReviewsModal);
            }} else {{
                initReviewsModal();
            }}
        }})();

        function openEmail(address, subject) {{
            var isMobile = /Android|iPhone|iPad|iPod|Opera Mini|IEMobile|WPDesktop/i.test(navigator.userAgent);
            var subjectEncoded = encodeURIComponent(subject);
            if (isMobile) {{
                window.location.href = 'mailto:' + address + '?subject=' + subjectEncoded;
            }} else {{
                window.open('https://mail.google.com/mail/?view=cm&fs=1&to=' + address + '&su=' + subjectEncoded, '_blank');
            }}
        }}

        function toggleMenu() {{
            document.getElementById('navLinks').classList.toggle('active');
        }}

        // Live Local Page Search for 30 Explore Destinations
        function handleExploreSearch() {{
            var input = document.getElementById('exploreSearchInput');
            var query = (input.value || '').trim().toLowerCase();
            var clearBtn = document.getElementById('clearExploreSearchBtn');
            var banner = document.getElementById('exploreSearchBanner');
            var matchCountEl = document.getElementById('exploreMatchCount');
            var termDisplayEl = document.getElementById('exploreTermDisplay');
            var noResults = document.getElementById('noExploreResults');
            var noResultsTerm = document.getElementById('noResultsTerm');

            if (query.length > 0) {{
                clearBtn.style.display = 'block';
            }} else {{
                clearBtn.style.display = 'none';
            }}

            var sections = document.querySelectorAll('.explore-cat-section');
            var totalMatches = 0;

            if (!query) {{
                banner.style.display = 'none';
                noResults.style.display = 'none';
                sections.forEach(function(section) {{
                    section.style.display = 'block';
                    var cards = section.querySelectorAll('.location-card');
                    cards.forEach(function(card) {{
                        card.style.display = 'block';
                    }});
                }});
                return;
            }}

            sections.forEach(function(section) {{
                var cards = section.querySelectorAll('.location-card');
                var sectionMatches = 0;
                cards.forEach(function(card) {{
                    var text = card.textContent.toLowerCase();
                    if (text.indexOf(query) !== -1) {{
                        card.style.display = 'block';
                        sectionMatches++;
                        totalMatches++;
                    }} else {{
                        card.style.display = 'none';
                    }}
                }});
                if (sectionMatches > 0) {{
                    section.style.display = 'block';
                }} else {{
                    section.style.display = 'none';
                }}
            }});

            if (totalMatches === 0) {{
                banner.style.display = 'none';
                noResults.style.display = 'block';
                noResultsTerm.textContent = query;
            }} else {{
                noResults.style.display = 'none';
                banner.style.display = 'flex';
                matchCountEl.textContent = totalMatches;
                termDisplayEl.textContent = query;
            }}
        }}

        function clearExploreSearch() {{
            var input = document.getElementById('exploreSearchInput');
            input.value = '';
            input.style.background = '#DBEAFE';
            input.style.borderColor = '#BFDBFE';
            handleExploreSearch();
            input.focus();
        }}
    </script>
</body>
</html>
"""
    with open('explore.html', 'w', encoding='utf-8') as f:
        f.write(explore_content)
        
    # 3. Generate sitemap.xml with all public pages
    print("Generating comprehensive sitemap.xml...")
    base_url = "https://cool-cat.co.za"
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url><loc>{base_url}/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>
    <url><loc>{base_url}/book</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.95</priority></url>
    <url><loc>{base_url}/rooms</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>
    <url><loc>{base_url}/guide</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>
    <url><loc>{base_url}/entertainment</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>
    <url><loc>{base_url}/explore</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>
    <url><loc>{base_url}/faq</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>
    <url><loc>{base_url}/terms</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>
    <url><loc>{base_url}/privacy</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>
    <url><loc>{base_url}/cancellation</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>
"""
    for loc in locations:
        sitemap += f"    <url><loc>{base_url}/explore/{loc['slug']}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n"
        
    sitemap += "</urlset>"
    
    with open('sitemap.xml', 'w', encoding='utf-8') as f:
        f.write(sitemap)
        
    print("=========================================")
    print(" Enhanced pSEO Generation Complete!")
    print(f" - {len(locations)} Explore Pages Generated")
    print(" - Categorized explore.html Created")
    print(" - Complete sitemap.xml Generated")
    print("=========================================")

if __name__ == "__main__":
    generate()
