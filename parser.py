# src/parser.py
from bs4 import BeautifulSoup

def parse_product_list(html: str):

    soup = BeautifulSoup(html, "lxml")
    products = []
    for card in soup.select(".product-card"):
        title_tag = card.select_one(".title")
        price_tag = card.select_one(".price")
        link_tag = card.select_one("a")

        title = title_tag.get_text(strip=True) if title_tag else None
        price = price_tag.get_text(strip=True) if price_tag else None
        link = link_tag["href"] if link_tag and link_tag.has_attr("href") else None

        products.append({"title": title, "price": price, "link": link})
    return products
