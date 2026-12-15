using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;

namespace SmallMart.Api.Tests;

[Collection("api")]
public class HealthTests(TestApp app)
{
    [Fact]
    public async Task Health_says_ok_when_the_database_answers()
    {
        var response = await app.CreateClient().GetAsync("/health");

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal("ok", body.GetProperty("status").GetString());
        Assert.Equal("ok", body.GetProperty("database").GetString());
        Assert.Equal("done", body.GetProperty("setup").GetString());
    }

    [Fact]
    public async Task The_api_starts_without_its_database_and_health_says_so()
    {
        await using var noDatabase = new NoDatabaseApp();

        // Before, the database setup threw during startup and the API never started.
        var response = await noDatabase.CreateClient().GetAsync("/health");

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal("unavailable", body.GetProperty("status").GetString());
        Assert.Equal("unreachable", body.GetProperty("database").GetString());
        Assert.Equal("pending", body.GetProperty("setup").GetString());
    }
}

/// <summary>The real API, pointed at a database server that is not there.</summary>
file sealed class NoDatabaseApp : WebApplicationFactory<Program>
{
    private readonly string _uploads = Path.Combine(Path.GetTempPath(), $"smallmart-test-{Guid.NewGuid():N}");

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment("Testing");
        // Nothing listens on port 1, so every connection is refused straight away.
        builder.UseSetting("ConnectionStrings:Default", "Host=127.0.0.1;Port=1;Database=none;Username=none;Password=none;Timeout=3");
        builder.UseSetting("Database:MigrateOnStartup", "true");
        builder.UseSetting("Jwt:Key", "test-signing-key-0123456789-0123456789");
        builder.UseSetting("Seed:AdminEmail", TestApp.AdminEmail);
        builder.UseSetting("Seed:AdminPassword", TestApp.AdminPassword);
        builder.UseSetting("Storage:Root", _uploads);
    }

    public override async ValueTask DisposeAsync()
    {
        await base.DisposeAsync();
        if (Directory.Exists(_uploads))
            Directory.Delete(_uploads, recursive: true);
    }
}
