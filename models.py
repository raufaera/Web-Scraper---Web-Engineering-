from django.db import models

class ScrapedData(models.Model):
    url = models.URLField()
    tag = models.CharField(max_length=100)
    content = models.TextField()
    scraped_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tag} from {self.url}"
