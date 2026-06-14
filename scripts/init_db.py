"""Script to initialize database tables (profiles and companies)."""

import asyncio
import sys
import os

# Add parent directory to sys.path so we can import from core
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import engine
from core.models import Base


async def init_db():
    print("Database initialization starting...")
    try:
        async with engine.begin() as conn:
            print("Creating tables defined in models...")
            await conn.run_sync(Base.metadata.create_all)
            print("Successfully created/verified 'profiles' and 'companies' tables!")
    except Exception as e:
        print(f"Failed to initialize database: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(init_db())
