from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, declarative_base

# A new database file named 'contracts.db' will be created
DATABASE_URL = "sqlite:///./contracts.db" 

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Contract(Base):
    """
    Database model to store extracted contract details.
    """
    __tablename__ = "contracts"
    id = Column(Integer, primary_key=True, index=True)
    
    # The 11 fields you want to extract
    vendor_entity_name = Column(String)
    oyo_entity_name = Column(String)
    agreement_start_date = Column(String)
    agreement_expiry_date = Column(String)
    service_description = Column(Text) # Text is for longer descriptions
    amount_and_currency = Column(String)
    auto_renew_clause_present = Column(String) # Stores "Yes" or "No"
    notice_days_for_auto_renewal = Column(String)
    duration_of_agreement = Column(String)
    termination_notice_days = Column(String)
    payment_terms = Column(String)
    
    # It's good practice to store the source filename for reference
    source_filename = Column(String)

# This command creates the 'contracts' table in the database if it doesn't exist
Base.metadata.create_all(bind=engine)

print("Database and 'contracts' table created successfully.")