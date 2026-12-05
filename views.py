import csv
import requests
from bs4 import BeautifulSoup
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from .forms import ScrapeForm
from .models import ScrapedData

def home(request):
    form = ScrapeForm()
    results = []
    error = None

    print("REQUEST METHOD:", request.method)  # DEBUG

    if request.method == 'POST':
        print("POST DATA:", request.POST)  # DEBUG

        form = ScrapeForm(request.POST)

        if form.is_valid():
            print("FORM IS VALID")  # DEBUG

            url = form.cleaned_data['url']
            tags = form.cleaned_data['tags']
            print("URL:", url)
            print("TAGS:", tags)

            try:
                response = requests.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')

                for tag in tags:
                    elements = soup.find_all(tag)
                    print(f"FOUND {len(elements)} elements for {tag}")

                    for el in elements:
                        # Handle images separately so we keep the source URL
                        if tag == 'img':
                            src = el.get('src')
                            if not src:
                                continue
                            alt_text = el.get('alt', '').strip()
                            payload = {
                                'tag': tag,
                                'content': src,
                                'image_src': src,
                                'image_alt': alt_text or 'Image'
                            }
                        else:
                            content = el.get_text(strip=True)
                            if not content:
                                continue
                            payload = {
                                'tag': tag,
                                'content': content,
                                'image_src': None,
                                'image_alt': None
                            }

                        results.append(payload)

                        ScrapedData.objects.create(
                            url=url,
                            tag=tag,
                            content=payload['content']
                        )

            except Exception as e:
                print("ERROR:", e)
                error = str(e)

        else:
            print("FORM ERRORS:", form.errors)  # DEBUG

    return render(request, 'home.html', {
        'form': form,
        'results': results,
        'error': error
    })



def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="data.csv"'
    writer = csv.writer(response)
    writer.writerow(['URL', 'Tag', 'Content', 'Date'])

    for obj in ScrapedData.objects.all().order_by('-scraped_at'):
        writer.writerow([obj.url, obj.tag, obj.content, obj.scraped_at])

    return response


def export_json(request):
    payload = [
        {
            'url': obj.url,
            'tag': obj.tag,
            'content': obj.content,
            'scraped_at': obj.scraped_at
        }
        for obj in ScrapedData.objects.all().order_by('-scraped_at')
    ]
    return JsonResponse(payload, safe=False)