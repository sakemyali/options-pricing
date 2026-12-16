import torch

from heston.model import decorrelate


def sorted_eigen(matrix):
    values, vectors = torch.linalg.eigh(matrix)
    order = torch.argsort(values, descending=True)
    return values[order], vectors[:, order]


def time_covariance(steps):
    k = torch.arange(1, steps + 1, dtype=torch.float64)
    return torch.minimum(k.view(-1, 1), k.view(1, -1))


def asset_correlation(case):
    n = case.assets
    return torch.full((n, n), case.correlation, dtype=torch.float64).fill_diagonal_(1.0)


def dimension_order(case):
    lam_t, _ = sorted_eigen(time_covariance(case.steps))
    lam_a, _ = sorted_eigen(asset_correlation(case))
    score = (lam_t.view(-1, 1) * lam_a.view(1, -1)).flatten()
    return torch.argsort(score, descending=True, stable=True)


def increment_basis(steps):
    lam, vec = sorted_eigen(time_covariance(steps))
    path = vec * lam.sqrt()
    return torch.diff(path, dim=0, prepend=torch.zeros_like(path[:1]))


def leading_directions(case, count):
    order = dimension_order(case)
    q = increment_basis(case.steps)
    _, vec_a = sorted_eigen(asset_correlation(case))
    n = case.assets
    rows = []
    for k in order[:count].tolist():
        b, f = divmod(k, n)
        asset = torch.outer(q[:, b], vec_a[:, f])
        rows.append(torch.cat([asset, torch.zeros_like(asset)], 1))
    return torch.stack(rows)


def sobol_bits(dims, points, seed, chunk=4096):
    engine = torch.quasirandom.SobolEngine(dims, scramble=True, seed=seed)
    parts = []
    for start in range(0, points, chunk):
        u = engine.draw(min(chunk, points - start), dtype=torch.float64)
        parts.append((u * 2 ** 23).to(torch.int32))
    return torch.cat(parts)


def shifted_normals(bits, shift):
    return torch.special.ndtri((2 * (bits ^ shift) + 1).float() * 2.0 ** -24)


class LeadingSobol:
    def __init__(self, case, lead, points, seed, device):
        self.case = case
        self.points = points
        self.lead = lead
        self.bits = sobol_bits(lead, points, seed).to(device)
        self.basis = leading_directions(case, lead).float().to(device)

    def shift(self, gen):
        return torch.randint(0, 2 ** 23, (self.lead,), generator=gen, device=gen.device, dtype=torch.int32)

    def batch(self, start, stop, shift, gen):
        q = shifted_normals(self.bits[start:stop], shift)
        xi = torch.randn(self.case.steps, stop - start, 2 * self.case.assets, generator=gen, device=gen.device)
        c = torch.einsum("smk,jsk->mj", xi, self.basis)
        return xi + torch.einsum("mj,jsk->smk", q - c, self.basis)


class FullSobol:
    def __init__(self, case, points, seed, device):
        self.case = case
        self.points = points
        n, s = case.assets, case.steps
        order = dimension_order(case)
        perm = torch.empty(2 * n * s, dtype=torch.long)
        perm[order] = torch.arange(n * s)
        perm[n * s:] = torch.arange(n * s, 2 * n * s)
        bits = sobol_bits(case.dims, points, seed)[:, perm]
        self.bits = bits.view(points, 2, s, n).permute(1, 2, 0, 3).contiguous().to(device)
        lam_t, vec_t = sorted_eigen(time_covariance(s))
        lam_a, vec_a = sorted_eigen(asset_correlation(case))
        self.scale = (lam_t.sqrt().view(-1, 1, 1) * lam_a.sqrt().view(1, 1, -1)).float().to(device)
        self.vol_scale = lam_t.sqrt().view(-1, 1, 1).float().to(device)
        self.vec_t = vec_t.float().to(device)
        self.vec_a = vec_a.float().to(device)

    def shift(self, gen):
        size = (2, self.case.steps, 1, self.case.assets)
        return torch.randint(0, 2 ** 23, size, generator=gen, device=gen.device, dtype=torch.int32)

    def batch(self, start, stop, shift, gen):
        z = shifted_normals(self.bits[:, :, start:stop], shift)
        n, s, b = self.case.assets, self.case.steps, stop - start
        path = (self.vec_t @ (z[0] * self.scale).reshape(s, b * n)).view(s, b, n) @ self.vec_a.T
        vol_path = (self.vec_t @ (z[1] * self.vol_scale).reshape(s, b * n)).view(s, b, n)
        asset = torch.diff(path, dim=0, prepend=torch.zeros_like(path[:1]))
        vol = torch.diff(vol_path, dim=0, prepend=torch.zeros_like(vol_path[:1]))
        return torch.cat([decorrelate(asset, self.case.correlation), vol], -1)
