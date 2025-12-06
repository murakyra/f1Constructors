import scrapy

class ConstructorsSpider(scrapy.Spider):
    name = "constructors"
    allowed_domains = ["statsf1.com"]
    
    custom_settings = {
        'FEED_FORMAT': 'csv',
        'FEED_URI': 'f1_race_results_1958_2025.csv',
        'ROBOTSTXT_OBEY': False,
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'DOWNLOAD_DELAY': 1,
    }

    def start_requests(self):
        # Loop dari 1958 sampai 2025
        for year in range(1958, 2026):
            url = f"https://www.statsf1.com/en/{year}.aspx"
            yield scrapy.Request(url=url, callback=self.parse, meta={'year': year})

    def parse(self, response):
        year = response.meta['year']
        table_id = 'ctl00_CPH_Main_TBL_CHP_Cst'
        
        # 1. AMBIL HEADER NAMA GRAND PRIX (Bahrain, Saudi Arabia, dll)
        race_names = response.xpath(f'//table[@id="{table_id}"]//tr[1]/td[contains(@class, "manche")]//span[contains(@class, "code")]/@title').getall()
        
        # 2. AMBIL BARIS DATA TIM
        rows = response.xpath(f'//table[@id="{table_id}"]//tr[not(contains(@class, "titre"))]')
        
        for row in rows:
            # Ambil Node Tim (link <a> pertama di kolom libelle)
            team_node = row.xpath('./td[contains(@class, "libelle")]//a[1]')
            team_name = team_node.xpath('.//text()').get()
            
            if team_name:
                # Ambil sel-sel poin (td di antara nama tim dan total)
                point_cells = row.xpath('./td[position() > 2 and position() < last()]')
                
                # Loop setiap kolom poin untuk dipasangkan dengan nama Grand Prix
                for i, cell in enumerate(point_cells):
                    if i < len(race_names):
                        race_name = race_names[i]
                        raw_points = cell.xpath('text()').get()
                        
                        # Bersihkan data poin
                        points = raw_points.strip() if raw_points else '0'
                        if points == '-': 
                            points = '0'
                        
                        # Output Final (Tanpa Slug)
                        yield {
                            'year': year,
                            'team_name': team_name.strip(),
                            'grand_prix': race_name,
                            'points': points
                        }