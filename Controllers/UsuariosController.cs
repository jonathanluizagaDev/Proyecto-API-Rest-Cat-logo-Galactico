using CatalogoGalacticoWebApi.Dtos;
using CatalogoGalacticoWebApi.Services;
using Microsoft.AspNetCore.Mvc;
namespace CatalogoGalacticoWebApi.Controllers;
[Route("api/usuarios")]
public class UsuariosController(IUsuarioService service) : ApiControllerBase
{
    [HttpPost]
    [Microsoft.AspNetCore.Authorization.AllowAnonymous]
    public async Task<IActionResult> Crear(UsuarioInput dto) => Enviar(await service.Crear(dto));
    [HttpGet("{id:int}")]
    public async Task<IActionResult> Uno(int id) => EsPropioOAdmin(id) ? Enviar(await service.Obtener(id)) : Forbid();

    private bool EsPropioOAdmin(int id) => User.FindFirst("sub")?.Value == id.ToString() || User.IsInRole("Administrador");

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Editar(int id, PerfilInput dto,
        [FromServices] CatalogoGalacticoWebApi.Data.AppDbContext db)
    {
        if (!EsPropioOAdmin(id)) return Forbid();
        var usuario = await db.Usuarios.FindAsync(id);
        if (usuario is null) return NotFound();
        if (string.IsNullOrWhiteSpace(dto.Nombre)) return BadRequest();
        usuario.Nombre = dto.Nombre.Trim();
        await db.SaveChangesAsync();
        return NoContent();
    }

    [HttpGet("administracion")]
    [Microsoft.AspNetCore.Authorization.Authorize(Roles = "Administrador")]
    public IActionResult Administracion() => Ok(new { mensaje = "Acceso administrativo autorizado" });
}
