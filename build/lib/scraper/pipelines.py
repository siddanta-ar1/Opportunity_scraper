import logging
from sqlalchemy.orm import sessionmaker

from database import SessionLocal, Opportunity, engine  # Import from our root database.py

logger = logging.getLogger(__name__)


class DatabasePipeline:
    def process_item(self, item, spider):
        db = SessionLocal()
        try:
            opportunity = Opportunity(
                title=item.get("title"),
                url=item.get("url"),
                description=item.get("description"),
            )
            db.add(opportunity)
            db.commit()
            logger.info(f"Saved opportunity: {item.get('title')}")
        except Exception as e:
            logger.error(f"Failed to save opportunity: {e}")
            db.rollback()
        finally:
            db.close()
        return item


class PostgresPipeline:
    def __init__(self):
        self.Session = sessionmaker(bind=engine)

    def open_spider(self, spider):
        self.session = self.Session()

    def close_spider(self, spider):
        self.session.close()

    def process_item(self, item, spider):
        # Check if link exists
        exists = self.session.query(Opportunity).filter_by(link=item["link"]).first()
        if not exists:
            # Pass all item fields (now including company)
            opp = Opportunity(**item)
            self.session.add(opp)
            self.session.commit()
        return item
