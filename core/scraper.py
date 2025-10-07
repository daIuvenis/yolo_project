import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import List, Dict, Generator


class YupooScraper:
    def __init__(self, driver, base_save_path="dataset/raw"):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.base_save_path = base_save_path
        self._ensure_save_directory_exists()

    def _ensure_save_directory_exists(self):
        if not os.path.exists(self.base_save_path):
            os.makedirs(self.base_save_path)

    def _get_headers(self):
        return {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': self.driver.current_url
        }

    def navigate_to_url(self, url: str) -> bool:
        try:
            self.driver.get(url)
            time.sleep(3)
            return True
        except Exception as e:
            print(f"Error navigating to {url}: {e}")
            return False

    def get_album_elements(self):
        try:
            return self.driver.find_elements(By.CLASS_NAME, 'album__main')
        except NoSuchElementException:
            print("No album elements found")
            return []

    def get_album_url(self, album_element):
        try:
            return album_element.get_attribute('href').strip()
        except Exception as e:
            print(f"Error getting album URL: {e}")
            return None

    def get_image_thumbnails(self):
        try:
            return self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.image__imagewrap'))
            )
        except TimeoutException:
            print("Timeout waiting for image thumbnails")
            return []

    def click_thumbnail(self, thumbnail):
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", thumbnail)
            time.sleep(0.5)

            self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.image__imagewrap')))

            try:
                thumbnail.click()
            except:
                self.driver.execute_script("arguments[0].click();", thumbnail)

            time.sleep(2)
            return True
        except Exception as e:
            print(f"Error clicking thumbnail: {e}")
            return False

    def get_large_image_url(self):
        try:
            selectors = [
                '.viewer__img',
                '.image__img',
                '.photo__img',
                'img[src*="photo"]',
                'img[src*="image"]'
            ]

            for selector in selectors:
                try:
                    large_image = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    if large_image:
                        image_url = large_image.get_attribute('src')
                        if image_url and self._is_valid_image_url(image_url):
                            return image_url
                except:
                    continue
            return None
        except Exception as e:
            print(f"Error getting image URL: {e}")
            return None

    def _is_valid_image_url(self, url: str) -> bool:
        if not url:
            return False
        invalid_patterns = ['data:image', 'placeholder', 'logo']
        valid_patterns = ['.jpg', '.jpeg', '.png', '.webp', 'yupoo.com/images']

        return (not any(pattern in url.lower() for pattern in invalid_patterns) and
                any(pattern in url.lower() for pattern in valid_patterns))

    def close_image_viewer(self):
        try:
            close_selectors = ['#viewer__close', '.viewer__close']
            for selector in close_selectors:
                try:
                    close_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.driver.execute_script("arguments[0].click();", close_button)
                    return True
                except:
                    continue
            return True
        except Exception as e:
            print(f"Error closing image viewer: {e}")
            return False

    def get_all_image_urls_from_album(self, album_url: str, max_images: int = 5) -> List[str]:
        if not self.navigate_to_url(album_url):
            return []

        thumbnails = self.get_image_thumbnails()
        if not thumbnails:
            return []

        image_urls = []
        for thumbnail in thumbnails[:max_images]:
            if self.click_thumbnail(thumbnail):
                large_url = self.get_large_image_url()
                if large_url:
                    image_urls.append(large_url)
                self.close_image_viewer()
                time.sleep(0.5)

        return image_urls

    def scrape_seller(self, seller_name: str, max_albums: int = 10) -> Generator[Dict, None, None]:
        base_url = f"https://{seller_name}.x.yupoo.com/albums?tab=gallery"
        if not self.navigate_to_url(base_url):
            return

        album_elements = self.get_album_elements()
        album_urls = [self.get_album_url(el) for el in album_elements if self.get_album_url(el)]

        print(f"Found {len(album_urls)} albums for seller {seller_name}")

        for album_url in album_urls[:max_albums]:
            print(f"Processing album: {album_url}")
            image_urls = self.get_all_image_urls_from_album(album_url)

            if image_urls:
                yield {
                    "seller_name": seller_name,
                    "source_url": album_url,
                    "image_urls": image_urls
                }