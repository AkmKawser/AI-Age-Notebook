"""Builds the HTML of the Project 2 WordPress getting-started checklist (doc 1.4). Usage: python build_rwp2_start.py <outdir>"""
import sys
_src = open(__file__.replace('build_rwp2_start.py', 'build_rwp_docs.py'), encoding='utf-8').read().split('META = ')[0]
exec(_src)
M2 = 'Series: Real-World Projects | Project 2: Publications, Videos and Courses for Bangladesh, built on WordPress | Planned on 2026-12-22 | Checklist, build still on hold'
d = [h1('Project 2 on WordPress: Getting Started Checklist (what to settle before building)'), meta(M2)]
d.append(h2('Why this checklist exists'))
d.append(p('A WordPress site is easy to start and hard to change once it has content, visitors and search rankings. A few choices, such as the host, the theme, the web address format and the course plugin, are cheap to decide now and expensive to change later. That is, the cost of a wrong choice grows with every page you publish.'))
d.append(p('Plugins can be added at any time, so they matter less than the choices in the first table. By this I mean: decide the first table before you build anything, and treat the plugin tables as a starting list that can change. The build itself stays on hold until the owner asks for it.'))
d.append(h2('Recommended choice (the single best option for each decision)'))
d.append(p('Where earlier tables list several options, this table gives one pick. That is, if the owner has no strong preference, use these. The owner may change any of them, and the course plugin is still confirmed by the one-week trial in doc 1.1.'))
d.append(table(['Decision', 'Best choice', 'Why'], [
    ['Hosting', 'A managed LiteSpeed WordPress host with a Singapore server, behind Cloudflare (free plan)', 'Good speed to Bangladesh, and LiteSpeed Cache works fully'],
    ['Cache', 'LiteSpeed Cache', 'Free, and it matches the server'],
    ['Theme', 'GeneratePress plus a child theme, with Elementor as the page builder', 'Light theme; the owner requires Elementor'],
    ['Images', 'ShortPixel with WebP', 'Simple and reliable'],
    ['SEO', 'Rank Math', 'The free version covers the needs'],
    ['Security', 'Wordfence plus two-factor login', 'Free and widely used'],
    ['Backups', 'UpdraftPlus to Google Drive, plus the host backups', 'A copy stored off the server'],
    ['Forms and email', 'Fluent Forms with FluentSMTP', 'Free, and emails stay out of spam'],
    ['Shop', 'WooCommerce', 'Works with the Bangladeshi payment plugins'],
    ['Course plugin', 'Tutor LMS', 'Free core, works with WooCommerce, popular in Bangladesh'],
    ['Free videos', 'YouTube embed', 'Free, no bandwidth cost'],
    ['Paid videos', 'Bunny Stream', 'Cheapest, locks playback to the site domain, signed links'],
    ['Payments', 'SSLCommerz as main gateway plus bKash direct', 'Cards, banking and wallets'],
]))
d.append(h2('1. Decide before you build'))
d.append(table(['Topic', 'What to decide', 'Why it matters later', 'Status'], [
    ['Hosting and server type', 'Pick a host that runs LiteSpeed to use LiteSpeed Cache. On Apache or Nginx hosting use WP Rocket (paid), W3 Total Cache or WP Super Cache', 'LiteSpeed Cache gives its full speed only on a LiteSpeed server', 'To decide'],
    ['Hosting location', 'A server near the visitors. Bangladesh hosting is fastest for local visitors but quality varies; Singapore or India is a common middle option', 'Changing host later means a migration', 'To decide'],
    ['Domain and HTTPS', 'Register the domain in the owner or organisation name. Use HTTPS from day one', 'Changing the domain later hurts search rankings', 'To decide'],
    ['Permalinks', 'Settings, Permalinks, "Post name"', 'Changing URLs after launch breaks links and rankings', 'To do at setup'],
    ['Theme', 'A light, well maintained theme (GeneratePress, Astra or Kadence) plus a child theme. Avoid heavy multipurpose themes', 'The theme sets the speed and how hard a redesign is', 'To decide'],
    ['Language and font', 'Bangla, English or both. Choose a Bangla web font early and check size on mobile', 'Adding a multilingual plugin after hundreds of posts is painful', 'To decide'],
    ['Content structure', 'Plan custom post types and categories (publications, videos, courses) before adding content', 'Moving content between types later is manual work', 'To decide'],
    ['Staging and backups', 'A separate staging site and automatic backups stored off the server, from day one', 'Updates can be tested without breaking the live site', 'To do at setup'],
]))
d.append(h2('2. Starter plugins'))
d.append(p('Keep the list short. Each plugin adds speed cost and security risk. That is, install a plugin only when a requirement needs it.'))
d.append(table(['Job', 'Options', 'Note'], [
    ['Cache and speed', 'LiteSpeed Cache (on LiteSpeed hosting) or WP Rocket', 'Install one cache plugin only, never two'],
    ['Image size', 'ShortPixel or Imagify, with WebP', 'Large images are the most common reason for slow pages'],
    ['SEO', 'Rank Math or Yoast SEO', 'Sitemap, titles, meta descriptions and schema'],
    ['Security', 'Wordfence or Patchstack, plus a login limiter and two-factor login', 'Optionally change the default /wp-admin login address'],
    ['Backups', 'UpdraftPlus or the host backups, stored off the server', 'A backup on the same server is not a real backup'],
    ['Courses (Release 2)', 'Tutor LMS or LearnDash (chosen by the one-week trial in doc 1.1)', 'Pick one early; switching later means moving every lesson and student progress'],
    ['Forms', 'Fluent Forms or WPForms with reCAPTCHA or Turnstile', 'Spam protection from the start'],
    ['Email sending', 'An SMTP plugin with a real mail service', 'Without it many WordPress emails land in spam'],
    ['Payments (later)', 'A bKash gateway plugin and the aggregator plugin from doc 1.2', 'Test in sandbox first'],
]))
d.append(h2('3. Video hosting: YouTube or a protected host'))
d.append(p('YouTube is free and fast, and WordPress shows it with the official embed player. A video set to Unlisted is hidden from search but anyone with the link can share it, so YouTube cannot protect paid lessons. That is, use YouTube for free content and a protected host for paid content.'))
d.append(table(['Content', 'Where to host', 'Reason'], [
    ['Free and public (publications, intros, free lessons)', 'YouTube embed. Use rel=0 so related videos stay on your own channel; load the player only when the visitor clicks play', 'Free, no bandwidth limit, adjusts to mobile data speed'],
    ['Paid lessons', 'Bunny Stream, Cloudflare Stream or Vimeo, with playback limited to the site domain', 'No ads, no related videos, links cannot be shared easily'],
    ['Mixed course', 'Free lessons on YouTube, paid lessons on the protected host, both inside the same course', 'Keeps cost low and paid content protected'],
]))
d.append(p('Note on ads: YouTube may show ads on embedded videos, and the revenue goes to the channel owner only if monetization is on. The open decision "Video hosting" in doc 1.1 stays open until the cost test is done.'))
d.append(h2('4. What to avoid'))
d.append(table(['Avoid', 'Why'], [
    ['Too many plugins (aim for fewer than about 20)', 'Each one slows the site and widens the attack surface. Delete unused plugins, do not only deactivate them'],
    ['Pirated or nulled themes and plugins', 'They often contain malware'],
    ['A page builder for everything', 'Builders add weight. Use Elementor only, never a second builder'],
    ['Editing the theme directly', 'Theme updates erase the change. Use a child theme'],
    ['Skipping updates', 'Out-of-date plugins are the main way WordPress sites are hacked. Update on staging first, then live'],
    ['The username "admin" and weak passwords', 'Easy targets. Turn on two-factor login'],
    ['Uploading video to WordPress itself', 'Large files slow the server and cost bandwidth. Use a video host'],
]))
d.append(h2('5. Fit with the Project 1 practices'))
d.append(p('The Project 1 practices still apply. The theme, child theme and our own plugin live in Git, CI runs PHP lint, coding standards and tests, and every change goes to staging before live (see doc 1.3, Step 8). WordPress content lives in the database and the uploads folder, so those need their own backup. They cannot be kept in Git. That is, code is versioned in Git and content is protected by backups.'))
d.append(h2('Checklist before the build starts'))
d.append(table(['#', 'Item', 'Owner decides or does', 'Done'], [
    ['1', 'Hosting provider and server type (LiteSpeed or not) chosen', 'Owner decides', 'No'],
    ['2', 'Domain registered and HTTPS plan agreed', 'Owner decides', 'No'],
    ['3', 'Theme and child theme chosen', 'Owner decides, developer advises', 'No'],
    ['4', 'Language and Bangla font chosen', 'Owner decides', 'No'],
    ['5', 'Content types and categories written down', 'Developer drafts, owner approves', 'No'],
    ['6', 'Staging site and off-server backups planned', 'Developer', 'No'],
    ['7', 'Cache, image, SEO, security, backup and email plugins chosen', 'Developer', 'No'],
    ['8', 'Free versus paid video split agreed', 'Owner decides', 'No'],
]))
save('p2_4_getting_started.html', 'Project 2 - Getting Started Checklist', d)
print('ok')
