import asyncio, os
from concurrent.futures import ThreadPoolExecutor
from temporalio.client import Client
from temporalio.worker import Worker
from .workflow import Remediation, execute
async def main():
    c = await Client.connect(os.getenv("TEMPORAL_ADDR", "localhost:7233"))
    with ThreadPoolExecutor(4) as pool:
        await Worker(c, task_queue="ran", workflows=[Remediation], activities=[execute], activity_executor=pool).run()
if __name__ == "__main__": asyncio.run(main())
