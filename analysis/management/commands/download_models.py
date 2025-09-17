"""
Django management command to download ML models
Usage: python manage.py download_models [--essential] [--force]
"""

from django.core.management.base import BaseCommand, CommandError
from analysis.model_manager import get_model_manager
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Download ML models for financial analysis'

    def add_arguments(self, parser):
        parser.add_argument(
            '--essential',
            action='store_true',
            help='Download only essential models (faster, smaller)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force redownload even if models exist',
        )
        parser.add_argument(
            '--model',
            type=str,
            help='Download a specific model by key',
        )
        parser.add_argument(
            '--status',
            action='store_true',
            help='Show model status without downloading',
        )
        parser.add_argument(
            '--cleanup',
            action='store_true',
            help='Clean up all cached models',
        )

    def handle(self, *args, **options):
        model_manager = get_model_manager()
        
        try:
            # Show status
            if options['status']:
                self.show_status(model_manager)
                return
            
            # Cleanup models
            if options['cleanup']:
                self.cleanup_models(model_manager)
                return
            
            # Download specific model
            if options['model']:
                self.download_single_model(model_manager, options['model'], options['force'])
                return
            
            # Download models
            if options['essential']:
                self.download_essential_models(model_manager, options['force'])
            else:
                self.download_all_models(model_manager, options['force'])
                
        except Exception as e:
            raise CommandError(f'Error: {e}')
    
    def show_status(self, model_manager):
        """Show model status"""
        self.stdout.write(self.style.SUCCESS('📊 Model Status Report'))
        self.stdout.write('=' * 50)
        
        status_data = model_manager.get_model_status()
        cache_info = model_manager.get_cache_size()
        recommendations = model_manager.get_model_recommendations()
        
        # Summary
        summary = status_data['summary']
        self.stdout.write(f"📁 Cache Directory: {status_data['cache_dir']}")
        self.stdout.write(f"📊 Models Downloaded: {summary['downloaded']}/{status_data['total_models']}")
        self.stdout.write(f"💾 Total Cache Size: {cache_info['total_size_mb']} MB ({cache_info['total_size_gb']} GB)")
        self.stdout.write(f"📄 Total Files: {cache_info['file_count']}")
        self.stdout.write('')
        
        # Essential models status
        self.stdout.write(self.style.WARNING('🔥 Essential Models:'))
        for model_key in recommendations['essential']:
            model_info = status_data['models'][model_key]
            status_icon = '✅' if model_info['downloaded'] else '❌'
            self.stdout.write(f"  {status_icon} {model_key}: {model_info['description']} ({model_info['size_mb']} MB)")
        
        self.stdout.write('')
        
        # All models status
        self.stdout.write(self.style.WARNING('📋 All Models:'))
        for model_key, model_info in status_data['models'].items():
            status_icon = '✅' if model_info['downloaded'] else '❌'
            self.stdout.write(f"  {status_icon} {model_key}: {model_info['description']} ({model_info['size_mb']} MB)")
    
    def download_essential_models(self, model_manager, force_redownload):
        """Download essential models"""
        self.stdout.write(self.style.SUCCESS('🔥 Downloading Essential Models'))
        self.stdout.write('=' * 50)
        
        recommendations = model_manager.get_model_recommendations()
        essential_models = recommendations['essential']
        total_size = recommendations['total_essential_size_mb']
        
        self.stdout.write(f"📦 Models to download: {len(essential_models)}")
        self.stdout.write(f"💾 Total download size: ~{total_size} MB")
        self.stdout.write('')
        
        for model_key in essential_models:
            self.stdout.write(f"⬇️  Downloading {model_key}...")
            try:
                result = model_manager.download_model(model_key, force_redownload)
                
                if result['status'] == 'downloaded':
                    self.stdout.write(self.style.SUCCESS(f"   ✅ {result['message']}"))
                elif result['status'] == 'already_downloaded':
                    self.stdout.write(self.style.WARNING(f"   ⚠️  {result['message']}"))
                else:
                    self.stdout.write(self.style.ERROR(f"   ❌ {result['message']}"))
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"   ❌ Error: {e}"))
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('🎉 Essential model download completed!'))
    
    def download_all_models(self, model_manager, force_redownload):
        """Download all models"""
        self.stdout.write(self.style.SUCCESS('📦 Downloading All Models'))
        self.stdout.write('=' * 50)
        
        results = model_manager.download_all_models(force_redownload)
        
        self.stdout.write(f"📊 Download Summary:")
        self.stdout.write(f"   ✅ Downloaded: {results['downloaded']}")
        self.stdout.write(f"   ⚠️  Already existed: {results['already_existed']}")
        self.stdout.write(f"   ❌ Errors: {results['errors']}")
        self.stdout.write(f"   💾 Total size: {results['total_size_mb']} MB")
        self.stdout.write('')
        
        # Show details
        for detail in results['details']:
            if detail['status'] == 'downloaded':
                self.stdout.write(self.style.SUCCESS(f"✅ {detail['model']}: {detail['message']}"))
            elif detail['status'] == 'already_downloaded':
                self.stdout.write(self.style.WARNING(f"⚠️  {detail['model']}: {detail['message']}"))
            else:
                self.stdout.write(self.style.ERROR(f"❌ {detail['model']}: {detail.get('message', 'Unknown error')}"))
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('🎉 Model download process completed!'))
    
    def download_single_model(self, model_manager, model_key, force_redownload):
        """Download a single model"""
        self.stdout.write(self.style.SUCCESS(f'⬇️  Downloading Model: {model_key}'))
        self.stdout.write('=' * 50)
        
        try:
            result = model_manager.download_model(model_key, force_redownload)
            
            if result['status'] == 'downloaded':
                self.stdout.write(self.style.SUCCESS(f"✅ {result['message']}"))
                self.stdout.write(f"📁 Path: {result['path']}")
                self.stdout.write(f"💾 Size: {result.get('size_mb', 'Unknown')} MB")
            elif result['status'] == 'already_downloaded':
                self.stdout.write(self.style.WARNING(f"⚠️  {result['message']}"))
            else:
                self.stdout.write(self.style.ERROR(f"❌ {result['message']}"))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error downloading {model_key}: {e}"))
    
    def cleanup_models(self, model_manager):
        """Clean up models"""
        self.stdout.write(self.style.WARNING('🧹 Cleaning Up Model Cache'))
        self.stdout.write('=' * 50)
        
        cache_info = model_manager.get_cache_size()
        self.stdout.write(f"📁 Cache directory: {cache_info['cache_dir']}")
        self.stdout.write(f"💾 Current size: {cache_info['total_size_mb']} MB")
        self.stdout.write(f"📄 Files to delete: {cache_info['file_count']}")
        
        try:
            import shutil
            if model_manager.cache_dir.exists():
                shutil.rmtree(model_manager.cache_dir)
                model_manager.cache_dir.mkdir(parents=True, exist_ok=True)
                model_manager.model_status = {}
                model_manager.save_model_status()
                
            self.stdout.write(self.style.SUCCESS('✅ Model cache cleaned successfully'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error cleaning cache: {e}"))
