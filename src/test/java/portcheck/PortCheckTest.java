package portcheck;

import java.net.InetAddress;
import java.net.ServerSocket;

/** Small dependency-free smoke tests. Run with assertions enabled. */
public final class PortCheckTest {
    private PortCheckTest() {
    }

    public static void main(String[] args) throws Exception {
        testInvalidPort();
        testInvalidArguments();
        testConnectsToListeningLocalPort();
        System.out.println("PortCheck tests passed.");
    }

    private static void testInvalidPort() {
        int result = PortCheck.run(new String[] {"localhost", "70000"});
        assert result == 2 : "invalid port should return exit code 2";
    }

    private static void testInvalidArguments() {
        assert PortCheck.run(new String[] {}) == 2;
        assert PortCheck.run(new String[] {"", "80"}) == 2;
        assert PortCheck.run(new String[] {"localhost", "abc"}) == 2;
        assert PortCheck.run(new String[] {"localhost", "80", "0"}) == 2;
        assert PortCheck.run(new String[] {"localhost", "80", "60001"}) == 2;
        assert PortCheck.run(new String[] {"--help"}) == 0;
    }

    private static void testConnectsToListeningLocalPort() throws Exception {
        try (ServerSocket server = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"))) {
            int port = server.getLocalPort();
            int result = PortCheck.run(new String[] {"127.0.0.1", Integer.toString(port), "1000"});
            assert result == 0 : "connection to local listening socket should succeed";
        }
    }
}
