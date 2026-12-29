#!/usr/bin/env python3
"""
Brazil CPC Precipitation Maps Extractor

This extractor produces map/image PNGs and stores them directly on disk.

Downloads precipitation total and anomaly maps from NOAA's Climate Prediction Center (CPC)
Specifically for Brazil region from the JAWF Monitoring system.

Downloads:
Observed Precipitation:
- 7-day, 15-day, and 30-day precipitation totals
- 7-day, 15-day, and 30-day precipitation anomalies

GFS Forecast Precipitation:
- Week 1 and Week 2 precipitation forecast totals
- Week 1 and Week 2 precipitation forecast anomalies

Saves to: assets/maps/CPC/Brazil/
  - precipitation/ (observed data)
  - precipitation_forecast/ (GFS forecasts)
"""

import os
import sys
import logging
import requests
from pathlib import Path
from typing import Dict, Optional
import time

# Ensure we can import helper utils regardless of execution context
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CPCPrecipitationMapsExtractor:
    def __init__(self):
        self.base_url = "https://www.cpc.ncep.noaa.gov/products/JAWF_Monitoring/Brazil"
        from runtime_config import assets_dir
        self.output_base_dir = assets_dir() / "maps/CPC/Brazil"
        
        # Create organized folder structure
        self.precipitation_dir = self.output_base_dir / "precipitation"
        self.forecast_dir = self.output_base_dir / "precipitation_forecast"
        
        self.precipitation_dir.mkdir(parents=True, exist_ok=True)
        self.forecast_dir.mkdir(parents=True, exist_ok=True)
        
        # Map configurations
        # Based on CPC JAWF Brazil structure: daily/p.{period}.figa.gif (total) and daily/p.{period}.figb.gif (anomaly)
        self.map_configs = [
            # 7-day maps
            {
                'period': '7day',
                'days': 7,
                'total_url': f"{self.base_url}/daily/p.7day.figa.gif",
                'anomaly_url': f"{self.base_url}/daily/p.7day.figb.gif",
                'total_filename': 'brazil_precipitation_7day_total.gif',
                'anomaly_filename': 'brazil_precipitation_7day_anomaly.gif'
            },
            # 15-day maps
            {
                'period': '15day',
                'days': 15,
                'total_url': f"{self.base_url}/daily/p.15day.figa.gif",
                'anomaly_url': f"{self.base_url}/daily/p.15day.figb.gif",
                'total_filename': 'brazil_precipitation_15day_total.gif',
                'anomaly_filename': 'brazil_precipitation_15day_anomaly.gif'
            },
            # 30-day maps
            {
                'period': '30day',
                'days': 30,
                'total_url': f"{self.base_url}/daily/p.30day.figa.gif",
                'anomaly_url': f"{self.base_url}/daily/p.30day.figb.gif",
                'total_filename': 'brazil_precipitation_30day_total.gif',
                'anomaly_filename': 'brazil_precipitation_30day_anomaly.gif'
            }
        ]
        
        # GFS Forecast configurations (Week 1 and Week 2)
        self.gfs_base_url = "https://www.cpc.ncep.noaa.gov/products/JAWF_Monitoring/GFS"
        self.gfs_forecast_configs = [
            # Week 1 forecasts
            {
                'period': 'week1',
                'total_url': f"{self.gfs_base_url}/BR_curr.p.gfs1a.gif",
                'anomaly_url': f"{self.gfs_base_url}/BR_curr.p.gfs1b.gif",
                'total_filename': 'brazil_gfs_forecast_week1_total.gif',
                'anomaly_filename': 'brazil_gfs_forecast_week1_anomaly.gif'
            },
            # Week 2 forecasts
            {
                'period': 'week2',
                'total_url': f"{self.gfs_base_url}/BR_curr.p.gfs2a.gif",
                'anomaly_url': f"{self.gfs_base_url}/BR_curr.p.gfs2b.gif",
                'total_filename': 'brazil_gfs_forecast_week2_total.gif',
                'anomaly_filename': 'brazil_gfs_forecast_week2_anomaly.gif'
            }
        ]
        
        # Setup session with retries
        self.session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10,
            pool_maxsize=10,
            max_retries=3
        )
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
        })

    def download_image(self, url: str, filename: str, output_dir: Path) -> bool:
        """Download a single image from URL to specified directory"""
        try:
            logger.info(f"Downloading {filename} from {url}")
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                file_path = output_dir / filename
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                
                # Check if file is valid (not too small)
                file_size = file_path.stat().st_size
                if file_size < 1000:
                    logger.warning(f"⚠️ Small file detected: {filename} ({file_size} bytes)")
                    return False
                
                logger.info(f"✅ Successfully saved {filename} ({file_size:,} bytes)")
                return True
            else:
                logger.error(f"❌ Failed to download {filename}: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error downloading {filename}: {e}")
            return False

    def run(self):
        """Download all configured precipitation maps"""
        logger.info("Starting Brazil CPC Precipitation Maps extraction...")
        logger.info(f"Output base directory: {self.output_base_dir}")
        logger.info(f"  - Precipitation: {self.precipitation_dir}")
        logger.info(f"  - Forecasts: {self.forecast_dir}")
        
        success_count = 0
        total_count = 0
        
        # Download observed precipitation maps (7, 15, 30 day)
        logger.info("\n" + "="*60)
        logger.info("DOWNLOADING OBSERVED PRECIPITATION MAPS")
        logger.info(f"Saving to: {self.precipitation_dir}")
        logger.info("="*60)
        
        for config in self.map_configs:
            logger.info(f"\n{'='*60}")
            logger.info(f"Processing {config['days']}-day precipitation maps")
            logger.info(f"{'='*60}")
            
            # Download total precipitation
            total_count += 1
            if self.download_image(config['total_url'], config['total_filename'], self.precipitation_dir):
                success_count += 1
            
            # Small delay between requests
            time.sleep(0.5)
            
            # Download anomaly precipitation
            total_count += 1
            if self.download_image(config['anomaly_url'], config['anomaly_filename'], self.precipitation_dir):
                success_count += 1
            
            # Small delay between different periods
            time.sleep(0.5)
        
        # Download GFS forecast maps (Week 1 and Week 2)
        logger.info("\n" + "="*60)
        logger.info("DOWNLOADING GFS PRECIPITATION FORECASTS")
        logger.info(f"Saving to: {self.forecast_dir}")
        logger.info("="*60)
        
        for config in self.gfs_forecast_configs:
            logger.info(f"\n{'='*60}")
            logger.info(f"Processing {config['period'].upper()} GFS forecast maps")
            logger.info(f"{'='*60}")
            
            # Download forecast total
            total_count += 1
            if self.download_image(config['total_url'], config['total_filename'], self.forecast_dir):
                success_count += 1
            
            # Small delay between requests
            time.sleep(0.5)
            
            # Download forecast anomaly
            total_count += 1
            if self.download_image(config['anomaly_url'], config['anomaly_filename'], self.forecast_dir):
                success_count += 1
            
            # Small delay between different periods
            time.sleep(0.5)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Extraction complete: {success_count}/{total_count} maps downloaded successfully")
        logger.info(f"{'='*60}")

if __name__ == "__main__":
    extractor = CPCPrecipitationMapsExtractor()
    extractor.run()


























