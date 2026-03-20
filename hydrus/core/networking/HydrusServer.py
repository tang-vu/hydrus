from twisted.web.http import _GenericHTTPChannelProtocol, HTTPChannel
from twisted.web.server import Site
from twisted.web.server import Request
from twisted.web.static import File as FileResource
from twisted.web.resource import Resource

from hydrus.core import HydrusConstants as HC
from hydrus.core import HydrusStaticDir
from hydrus.core.networking import HydrusServerRequest
from hydrus.core.networking import HydrusServerResources

LOCAL_DOMAIN = HydrusServerResources.HydrusDomain( True )
REMOTE_DOMAIN = HydrusServerResources.HydrusDomain( False )

class FatHTTPChannel( HTTPChannel ):
    """
    A custom HTTP channel that allows larger request headers and body lengths.
    """
    
    MAX_LENGTH = 2 * 1048576
    totalHeadersSize = 2 * 1048576 # :^)
    

class HydrusService( Site ):
    """
    The base Twisted Site class for Hydrus network services.
    Handles routing, request logging, and server version headers.
    """
    
    def __init__( self, service ):
        
        self._service = service
        
        self.hydrus_favicon = FileResource( HydrusStaticDir.GetStaticPath( 'hydrus.ico' ), defaultType = 'image/x-icon' )
        
        service_type = self._service.GetServiceType()
        
        if service_type == HC.CLIENT_API_SERVICE:
            
            self._server_version_string = '{}/{} ({})'.format( HC.service_string_lookup[ service_type ], str( HC.CLIENT_API_VERSION ), str( HC.SOFTWARE_VERSION ) )
            
        else:
            
            self._server_version_string = '{}/{}'.format( HC.service_string_lookup[ service_type ], str( HC.NETWORK_VERSION ) )
            
        
        root = self._InitRoot()
        
        super().__init__( root )
        
        self.protocol = self._ProtocolFactory
        
        if service.LogsRequests():
            
            self.requestFactory = HydrusServerRequest.HydrusRequestLogging
            
        else:
            
            self.requestFactory = HydrusServerRequest.HydrusRequest
            
        
    
    def _InitRoot( self ):
        """
        Initialize and return the root Resource for this service.
        
        Returns:
            Resource: The root resource with basic endpoints like favicon and robots.txt.
        """
        
        root = Resource()
        
        root.putChild( b'', HydrusServerResources.HydrusResourceWelcome( self._service, REMOTE_DOMAIN ) )
        root.putChild( b'favicon.ico', self.hydrus_favicon )
        root.putChild( b'robots.txt', HydrusServerResources.HydrusResourceRobotsTXT( self._service, REMOTE_DOMAIN ) )
        
        return root
        
    
    def _ProtocolFactory( self ):
        """
        Create and return the protocol instance for handling HTTP requests.
        
        Returns:
            _GenericHTTPChannelProtocol: The protocol wrapping FatHTTPChannel.
        """
        
        return _GenericHTTPChannelProtocol( FatHTTPChannel() )
        
    
    def getResourceFor( self, request: Request ):
        """
        Get the appropriate resource for a given request and set server headers.
        
        Args:
            request (Request): The incoming HTTP request.
            
        Returns:
            Resource: The resource that will handle the request.
        """
        
        request.setHeader( 'Server', self._server_version_string )
        request.setHeader( 'Hydrus-Server', self._server_version_string )
        
        return Site.getResourceFor( self, request )
