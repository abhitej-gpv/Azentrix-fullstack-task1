from apscheduler.schedulers.blocking import BlockingScheduler
from main import etl_pipeline

if __name__ == "__main__":
    print("Executing immediate ETL pipeline run on startup...")
    etl_pipeline()

    # Initialize BlockingScheduler
    scheduler = BlockingScheduler()

    # Schedule the job to run every 24 hours
    scheduler.add_job(
        etl_pipeline,
        trigger='interval',
        hours=24
    )

    print("Scheduler Started... Running every 24 hours. Press Ctrl+C to exit.")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")
