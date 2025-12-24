import sys
import os
from sqlalchemy.orm import sessionmaker

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from database import engine, Opportunity

class PostgresPipeline:
    def __init__(self):
        self.Session = sessionmaker(bind=engine)

    def open_spider(self, spider):
        self.session = self.Session()

    def close_spider(self, spider):
        self.session.close()

    def process_item(self, item, spider):
        try:
            exists = self.session.query(Opportunity).filter_by(link=item['link']).first()
            if not exists:
                opp = Opportunity(**item)
                self.session.add(opp)
                self.session.commit()
                print(f"--> [DB SUCCESS] Saved: {item['title'][:30]}")
            else:
                print(f"--> [DB SKIP] Duplicate: {item['link']}")
        except Exception as e:
            print(f"--> [DB ERROR] {e}")
            self.session.rollback()
        return item