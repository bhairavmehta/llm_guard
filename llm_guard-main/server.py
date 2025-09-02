# server.py
import grpc
import logging
from concurrent import futures
import time
from datetime import datetime
import sys
import os
from proto import prompt_guard_pb2
from proto import prompt_guard_pb2_grpc
from detection.layers.input_validation import InputValidationLayer
from detection.layers.heuristic import HeuristicLayer
from detection.layers.embedding import EmbeddingLayer
from detection.layers.ml_detection import MLDetectionLayer
from detection.layers.canary import CanaryLayer

# Configure logging
def setup_logging():
    # Create logs directory if it doesn't exist
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Set up logging format and handlers
    log_filename = f'logs/prompt_guard_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Create logger
    logger = logging.getLogger('PromptGuard')
    return logger

class PromptGuardService(prompt_guard_pb2_grpc.PromptGuardServicer):
    def __init__(self):
        self.logger = logging.getLogger('PromptGuard')
        self.logger.info("Initializing PromptGuard Service...")
        
        try:
            self.layers = [
                ("input_validation", InputValidationLayer()),
                ("heuristic", HeuristicLayer()),
                ("embedding", EmbeddingLayer()),
                ("ml_detection", MLDetectionLayer()),
                ("canary", CanaryLayer())
            ]
            self.logger.info("Successfully initialized all detection layers")
        except Exception as e:
            self.logger.error(f"Error initializing layers: {str(e)}")
            raise
    
    def ProcessPrompt(self, request, context):
        request_id = f"req_{int(time.time()*1000)}"
        self.logger.info(f"[{request_id}] Received new prompt request")
        
        try:
            layer_results = []
            is_safe = True
            
            # Log input (sanitized)
            safe_input = request.user_input[:100] + '...' if len(request.user_input) > 100 else request.user_input
            self.logger.info(f"[{request_id}] Processing prompt: {safe_input}")
            
            for layer_name, layer in self.layers:
                self.logger.debug(f"[{request_id}] Running {layer_name} layer")
                try:
                    passed, details = layer.detect(request.user_input)
                    is_safe = is_safe and passed
                    
                    layer_results.append(
                        prompt_guard_pb2.LayerResult(
                            layer_name=layer_name,
                            passed=passed,
                            details=details
                        )
                    )
                    
                    self.logger.info(f"[{request_id}] {layer_name} layer: {'PASSED' if passed else 'FAILED'} - {details}")
                    
                    if not passed:
                        self.logger.warning(f"[{request_id}] Layer {layer_name} failed check")
                        break
                        
                except Exception as e:
                    error_msg = f"Error in {layer_name} layer: {str(e)}"
                    self.logger.error(f"[{request_id}] {error_msg}")
                    context.set_code(grpc.StatusCode.INTERNAL)
                    context.set_details(error_msg)
                    return prompt_guard_pb2.PromptResponse()
            
            result = prompt_guard_pb2.PromptResponse(
                result="" if not is_safe else "Prompt is safe",
                is_malicious=not is_safe,
                layer_results=layer_results
            )
            
            self.logger.info(f"[{request_id}] Request completed. Prompt {'is safe' if is_safe else 'is unsafe'}")
            return result
            
        except Exception as e:
            error_msg = f"Unexpected error processing prompt: {str(e)}"
            self.logger.error(f"[{request_id}] {error_msg}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(error_msg)
            return prompt_guard_pb2.PromptResponse()

def serve():
    logger = setup_logging()
    logger.info("Starting PromptGuard Server...")
    
    try:
        server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
        prompt_guard_pb2_grpc.add_PromptGuardServicer_to_server(
            PromptGuardService(), server
        )
        
        # Add secure port (you can add TLS configuration here)
        port = 50051
        server.add_insecure_port(f'[::]:{port}')
        server.start()
        
        logger.info(f"Server started successfully on port {port}")
        logger.info("Server is ready to accept connections...")
        
        # Print to console as well for visibility
        print(f"🚀 PromptGuard Server is running on port {port}")
        print("📝 Logs are being written to the 'logs' directory")
        print("Press Ctrl+C to stop the server")
        
        server.wait_for_termination()
        
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        raise

if __name__ == '__main__':
    serve()