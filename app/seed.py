from .db import connect,migrate
def main():
 migrate()
 with connect() as d:
  d.execute("INSERT OR IGNORE INTO plans VALUES('free',1000,100000,1)");d.execute("INSERT OR IGNORE INTO plans VALUES('pro',10000,1000000,1)");d.execute("INSERT OR IGNORE INTO tenants VALUES('tenant-a','Demo','free','active')");d.execute("INSERT OR IGNORE INTO tenants VALUES('tenant-b','Other','free','active')")
 print('Seeded plans and tenants')
if __name__=='__main__':main()
