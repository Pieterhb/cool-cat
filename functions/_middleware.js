/**
 * Cloudflare Pages Middleware for cool-cat.co.za
 * Handles backend technical SEO:
 * 1. 301 Permanent Redirect from www to non-www (apex) domain (resolving alternative page canonical errors)
 * 2. 301 Permanent Redirect for legacy test-calendar routes (eliminating redirect chains and loops)
 * 3. 301 Permanent Redirect for common legacy aliases and 404 prevention
 * 4. 301 Trailing-slash normalization for clean canonical URLs
 */
export async function onRequest(context) {
  const { request, next } = context;
  const url = new URL(request.url);

  // 0. Block direct public access to backup files, dev scripts, templates, and raw data
  const decodedPath = decodeURIComponent(url.pathname).toLowerCase();
  if (
    decodedPath.includes('_backup') ||
    decodedPath === '/index backup.txt' ||
    decodedPath === '/pseo_template.html' ||
    decodedPath.endsWith('.py') ||
    decodedPath.endsWith('.bat') ||
    decodedPath.startsWith('/data/')
  ) {
    return new Response('Not Found', { status: 404 });
  }

  // 1-4. Single-hop canonicalization: apex domain, legacy aliases, trailing slash, and .html stripping
  const target = new URL(request.url);
  let targetPath = url.pathname;

  if (targetPath.length > 1 && targetPath.endsWith('/') && !targetPath.startsWith('/api/')) {
    targetPath = targetPath.slice(0, -1);
  }

  const legacyRedirects = {
    '/test-calendar': '/book',
    '/test-calendar.html': '/book',
    '/cancellation-policy': '/cancellation',
    '/cancellation-policy.html': '/cancellation',
    '/terms-and-conditions': '/terms',
    '/terms-and-conditions.html': '/terms',
    '/privacy-policy': '/privacy',
    '/privacy-policy.html': '/privacy',
    '/booking': '/book',
    '/booking.html': '/book',
    '/accommodation': '/rooms',
    '/accommodations': '/rooms',
    '/rates': '/rooms',
    '/rates.html': '/rooms',
    '/pricing': '/rooms',
    '/pricing.html': '/rooms',
    '/contact': '/',
    '/contact.html': '/',
    '/about': '/',
    '/about.html': '/',
    '/grand-opening-special': '/rooms',
    '/grand-opening-special.html': '/rooms',
    '/cdn-cgi/l/email-protection': '/',
  };

  if (legacyRedirects[targetPath]) {
    targetPath = legacyRedirects[targetPath];
  } else if (targetPath === '/index.html') {
    targetPath = '/';
  } else if (targetPath.endsWith('.html') && targetPath !== '/404.html' && !targetPath.startsWith('/api/')) {
    targetPath = targetPath.slice(0, -5);
  }

  // Redirect legacy cache-busted stylesheet URLs to the current stylesheet (prevents 404s on cached HTML)
  const CURRENT_CSS = '/styles-v1798542099.css';
  if (/^\/styles-v\d+\.css$/.test(targetPath) && targetPath !== CURRENT_CSS) {
    target.pathname = CURRENT_CSS;
    target.search = '';
    if (url.hostname === 'www.cool-cat.co.za') {
      target.hostname = 'cool-cat.co.za';
    }
    return Response.redirect(target.toString(), 301);
  }

  const needsHostRedirect = url.hostname === 'www.cool-cat.co.za';
  if (needsHostRedirect || targetPath !== url.pathname) {
    if (needsHostRedirect) {
      target.hostname = 'cool-cat.co.za';
    }
    target.pathname = targetPath;
    return Response.redirect(target.toString(), 301);
  }

  const response = await next();

  // Prevent search engines from indexing API endpoints
  if (url.pathname.startsWith('/api/')) {
    const headers = new Headers(response.headers);
    headers.set('X-Robots-Tag', 'noindex, nofollow');
    return new Response(response.body, {
      status: response.status,
      statusText: response.statusText,
      headers,
    });
  }

  return response;
}
